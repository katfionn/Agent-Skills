#!/usr/bin/env python3
"""1Panel v2 Multi-Server API Client Core & Unified CLI (Zero-Dependency Python 3 stdlib).

Multi-Server Configuration (env-first, automatic fallback to `<skill_dir>/.env`):
  1. JSON list (`ONEPANEL_SERVERS` or `ONEPANEL_SERVERS=@./servers.json`):
     [
       {"name": "prod", "url": "https://prod.example.com:9999", "api_key": "...", "policy": "strict"},
       {"name": "dev",  "url": "http://192.168.1.20:9999",      "api_key": "...", "policy": "unrestricted"}
     ]
  2. Named per-server environment variables (case-insensitive server name):
     ONEPANEL_<SERVER_NAME>_URL
     ONEPANEL_<SERVER_NAME>_API_KEY
     ONEPANEL_<SERVER_NAME>_POLICY        (strict | read-only | unrestricted; default: strict)
     ONEPANEL_<SERVER_NAME>_INSTALL_DIR   (optional; defaults to global ONEPANEL_INSTALL_DIR)
     ONEPANEL_<SERVER_NAME>_SKIP_TLS_VERIFY
     ONEPANEL_<SERVER_NAME>_TIMEOUT_MS
  3. Single-server fallback (backwards compatible):
     ONEPANEL_BASE_URL / ONEPANEL_API_KEY / ONEPANEL_POLICY (or ONEPANEL_PERMISSION_MODE)

Default server selection:
  - `--server <name>` (or `--profile <name>`) selects an explicit server.
  - Otherwise uses `ONEPANEL_DEFAULT_SERVER` if set.
  - Otherwise auto-selects if exactly 1 server is configured.
  - If multiple servers exist without `--server` or `ONEPANEL_DEFAULT_SERVER`, refuses to guess
    and lists all available server names so the agent asks the user.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import onepanel_policy as policy

SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_ENV_FILE = SKILL_DIR / ".env"
OPENAPI_PATH = SKILL_DIR / "references" / "openapi_docs.json"

URL_ENV_KEYS = ("ONEPANEL_BASE_URL", "ONEPANEL_URL", "PANEL_HOST", "PANEL_URL")
KEY_ENV_KEYS = ("ONEPANEL_API_KEY", "PANEL_API_KEY", "PANEL_ACCESS_TOKEN")
TIMEOUT_MS_KEYS = ("ONEPANEL_TIMEOUT_MS",)
TIMEOUT_SEC_KEYS = ("ONEPANEL_TIMEOUT",)
SKIP_TLS_KEYS = ("ONEPANEL_SKIP_TLS_VERIFY",)
VERIFY_SSL_KEYS = ("ONEPANEL_VERIFY_SSL",)
POLICY_KEYS = ("ONEPANEL_POLICY", "ONEPANEL_PERMISSION_MODE")
INSTALL_DIR_KEYS = ("ONEPANEL_INSTALL_DIR", "ONEPANEL_INSTALL_DIRS")
L0_SCRIPTS_KEYS = ("ONEPANEL_L0_SCRIPTS",)
L0_COMMANDS_KEYS = ("ONEPANEL_L0_COMMANDS",)
SERVERS_JSON_KEYS = ("ONEPANEL_SERVERS",)
DEFAULT_SERVER_KEYS = ("ONEPANEL_DEFAULT_SERVER",)

# Matches ONEPANEL_<SERVER_NAME>_<FIELD> (case-insensitive)
NAMED_SERVER_RE = re.compile(
    r"^ONEPANEL_([A-Za-z0-9][A-Za-z0-9_-]*?)_(BASE_URL|URL|API_KEY|KEY|POLICY|PERMISSION_MODE|INSTALL_DIR|INSTALL_DIRS|SKIP_TLS_VERIFY|TIMEOUT_MS)$",
    re.IGNORECASE,
)

RESERVED_SERVER_PREFIXES = {"BASE", "DEFAULT", "L0", "L0_SCRIPT", "L0_COMMAND", "PERMISSION", "SKIP_TLS", "VERIFY"}


def parse_dotenv(env_path: Path) -> Dict[str, str]:
    """Parse a .env file with support for single-line and multiline quoted values."""
    values: Dict[str, str] = {}
    if not env_path.is_file():
        return values

    content = env_path.read_text(encoding="utf-8")
    i = 0
    n = len(content)

    while i < n:
        while i < n and content[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        if content[i] == "#":
            while i < n and content[i] != "\n":
                i += 1
            continue

        if content.startswith("export ", i):
            i += len("export ")
            while i < n and content[i] in " \t":
                i += 1

        key_start = i
        while i < n and content[i] not in "=\r\n":
            i += 1
        if i >= n or content[i] != "=":
            while i < n and content[i] != "\n":
                i += 1
            continue
        key = content[key_start:i].strip()
        i += 1

        while i < n and content[i] in " \t":
            i += 1

        if i >= n or content[i] in "\r\n":
            if key:
                values[key] = ""
            continue

        quote = content[i]
        if quote in ('"', "'"):
            i += 1
            buf: List[str] = []
            while i < n:
                ch = content[i]
                if ch == "\\" and quote == '"' and i + 1 < n:
                    nxt = content[i + 1]
                    if nxt == "n":
                        buf.append("\n")
                    elif nxt == "r":
                        buf.append("\r")
                    elif nxt == "t":
                        buf.append("\t")
                    elif nxt in ('"', "\\"):
                        buf.append(nxt)
                    else:
                        buf.append("\\" + nxt)
                    i += 2
                    continue
                if ch == quote:
                    i += 1
                    break
                buf.append(ch)
                i += 1
            while i < n and content[i] != "\n":
                i += 1
            if key:
                values[key] = "".join(buf)
        else:
            val_start = i
            while i < n and content[i] not in "\r\n":
                i += 1
            raw_val = content[val_start:i]
            raw_val = re.sub(r"\s+#.*$", "", raw_val).strip()
            if key:
                values[key] = raw_val

    return values


def _parse_bool(raw: Any, default: bool = False) -> bool:
    if isinstance(raw, bool):
        return raw
    val = str(raw).strip().lower()
    if val in ("1", "true", "yes", "on"):
        return True
    if val in ("0", "false", "no", "off"):
        return False
    return default


def _normalize_url(raw: Optional[str]) -> Optional[str]:
    if not raw or not str(raw).strip():
        return None
    u = str(raw).strip().rstrip("/")
    if u.endswith("/api/v2"):
        u = u[: -len("/api/v2")].rstrip("/")
    return u


def _canonical_server_key(name: str) -> str:
    """Normalize server name for matching (case-insensitive, '-' and '_' equivalent)."""
    return re.sub(r"[\s-]+", "_", name.strip().lower())


def _resolve_value(
    keys: Tuple[str, ...],
    dotenv_values: Dict[str, str],
    env_file_label: str,
) -> Tuple[Optional[str], str]:
    env_ci = {k.upper(): (k, v) for k, v in os.environ.items()}
    dot_ci = {k.upper(): (k, v) for k, v in dotenv_values.items()}
    for k in keys:
        ku = k.upper()
        if ku in env_ci and env_ci[ku][1].strip() != "":
            return env_ci[ku][1].strip(), f"env:{env_ci[ku][0]}"
    for k in keys:
        ku = k.upper()
        if ku in dot_ci and dot_ci[ku][1].strip() != "":
            return dot_ci[ku][1].strip(), f"{env_file_label}:{dot_ci[ku][0]}"
    return None, "unset"


def _load_servers_json(raw: str, source: str) -> List[Tuple[Dict[str, Any], str]]:
    text = raw.strip()
    if text.startswith("@"):
        fpath = Path(text[1:].strip())
        if not fpath.is_absolute():
            fpath = SKILL_DIR / fpath
        if not fpath.is_file():
            raise FileNotFoundError(f"ONEPANEL_SERVERS file not found: {fpath}")
        text = fpath.read_text(encoding="utf-8").strip()
        source = f"{source}->{fpath.name}"
    parsed = json.loads(text)
    if not isinstance(parsed, list):
        raise ValueError("ONEPANEL_SERVERS must be a JSON array of server objects.")
    out: List[Tuple[Dict[str, Any], str]] = []
    for item in parsed:
        if isinstance(item, dict):
            out.append((item, source))
    return out


def _apply_named_vars(
    servers_by_key: Dict[str, Dict[str, Any]],
    mapping: Dict[str, str],
    source_prefix: str,
    defaults: Dict[str, Any],
) -> None:
    for raw_k, raw_v in mapping.items():
        if not raw_v or not raw_v.strip():
            continue
        m = NAMED_SERVER_RE.match(raw_k.strip())
        if not m:
            continue
        srv_raw = m.group(1)
        field = m.group(2).upper()
        if srv_raw.upper() in RESERVED_SERVER_PREFIXES:
            continue

        ckey = _canonical_server_key(srv_raw)
        if ckey not in servers_by_key:
            servers_by_key[ckey] = {
                "name": srv_raw.lower(),
                "base_url": None,
                "base_url_source": "unset",
                "api_key": None,
                "api_key_source": "unset",
                "policy": defaults["policy"],
                "policy_source": defaults["policy_source"],
                "timeout_sec": defaults["timeout_sec"],
                "timeout_source": defaults["timeout_source"],
                "skip_tls_verify": defaults["skip_tls_verify"],
                "tls_source": defaults["tls_source"],
                "install_dirs": list(defaults["install_dirs"]),
                "install_dirs_source": defaults["install_dirs_source"],
                "l0_scripts": list(defaults["l0_scripts"]),
                "l0_commands": list(defaults["l0_commands"]),
            }

        srv = servers_by_key[ckey]
        src = f"{source_prefix}:{raw_k}"
        if field in ("URL", "BASE_URL"):
            srv["base_url"] = _normalize_url(raw_v)
            srv["base_url_source"] = src
        elif field in ("API_KEY", "KEY"):
            srv["api_key"] = raw_v.strip()
            srv["api_key_source"] = src
        elif field in ("POLICY", "PERMISSION_MODE"):
            srv["policy"] = policy.normalize_policy(raw_v, default="strict")
            srv["policy_source"] = src
        elif field in ("INSTALL_DIR", "INSTALL_DIRS"):
            srv["install_dirs"] = policy.parse_multi_value(raw_v, SKILL_DIR, allow_comma_split=True)
            srv["install_dirs_source"] = src
        elif field == "SKIP_TLS_VERIFY":
            srv["skip_tls_verify"] = _parse_bool(raw_v, False)
            srv["tls_source"] = src
        elif field == "TIMEOUT_MS":
            try:
                srv["timeout_sec"] = max(1.0, float(raw_v) / 1000.0)
                srv["timeout_source"] = src
            except ValueError:
                pass


def load_all_config(env_file: Optional[Path] = None) -> Dict[str, Any]:
    """Load global settings and all configured servers (env-first, .env fallback)."""
    target_env = env_file if env_file is not None else DEFAULT_ENV_FILE
    dotenv_values = parse_dotenv(target_env)
    env_label = f".env({target_env.name})"

    # Global defaults
    timeout_sec = 30.0
    timeout_source = "default(30000ms)"
    raw_ms, ms_src = _resolve_value(TIMEOUT_MS_KEYS, dotenv_values, env_label)
    if raw_ms is not None:
        try:
            timeout_sec = max(1.0, float(raw_ms) / 1000.0)
            timeout_source = ms_src
        except ValueError:
            pass
    else:
        raw_s, s_src = _resolve_value(TIMEOUT_SEC_KEYS, dotenv_values, env_label)
        if raw_s is not None:
            try:
                timeout_sec = max(1.0, float(raw_s))
                timeout_source = s_src
            except ValueError:
                pass

    skip_tls = False
    tls_source = "default(false)"
    raw_skip, skip_src = _resolve_value(SKIP_TLS_KEYS, dotenv_values, env_label)
    if raw_skip is not None:
        skip_tls = _parse_bool(raw_skip, False)
        tls_source = skip_src
    else:
        raw_verify, verify_src = _resolve_value(VERIFY_SSL_KEYS, dotenv_values, env_label)
        if raw_verify is not None:
            skip_tls = not _parse_bool(raw_verify, True)
            tls_source = verify_src

    global_policy = "strict"
    global_policy_src = "default(strict)"
    raw_pol, pol_src = _resolve_value(POLICY_KEYS, dotenv_values, env_label)
    if raw_pol is not None:
        global_policy = policy.normalize_policy(raw_pol, default="strict")
        global_policy_src = pol_src

    raw_install_dir, install_dir_src = _resolve_value(INSTALL_DIR_KEYS, dotenv_values, env_label)
    if raw_install_dir is not None:
        install_dirs = policy.parse_multi_value(raw_install_dir, SKILL_DIR, allow_comma_split=True)
    else:
        install_dirs = ["/opt/1panel"]
        install_dir_src = "default(/opt/1panel)"

    raw_l0_scripts, l0_scripts_src = _resolve_value(L0_SCRIPTS_KEYS, dotenv_values, env_label)
    idx_scripts, idx_scripts_srcs = policy.collect_indexed_vars("ONEPANEL_L0_SCRIPT", dotenv_values)
    l0_scripts = policy.parse_multi_value(raw_l0_scripts, SKILL_DIR, indexed_values=idx_scripts, allow_comma_split=True)
    script_sources = ([l0_scripts_src] if l0_scripts_src != "unset" else []) + idx_scripts_srcs

    raw_l0_cmds, l0_cmds_src = _resolve_value(L0_COMMANDS_KEYS, dotenv_values, env_label)
    idx_cmds, idx_cmds_srcs = policy.collect_indexed_vars("ONEPANEL_L0_COMMAND", dotenv_values)
    l0_commands = policy.parse_multi_value(raw_l0_cmds, SKILL_DIR, indexed_values=idx_cmds, allow_comma_split=False)
    cmd_sources = ([l0_cmds_src] if l0_cmds_src != "unset" else []) + idx_cmds_srcs

    defaults = {
        "policy": global_policy,
        "policy_source": global_policy_src,
        "timeout_sec": timeout_sec,
        "timeout_source": timeout_source,
        "skip_tls_verify": skip_tls,
        "tls_source": tls_source,
        "install_dirs": install_dirs,
        "install_dirs_source": install_dir_src,
        "l0_scripts": l0_scripts,
        "l0_commands": l0_commands,
    }

    servers_by_key: Dict[str, Dict[str, Any]] = {}

    # 1. Load ONEPANEL_SERVERS JSON list (env first, fallback .env)
    raw_servers, servers_src = _resolve_value(SERVERS_JSON_KEYS, dotenv_values, env_label)
    if raw_servers:
        for obj, src in _load_servers_json(raw_servers, servers_src):
            name = str(obj.get("name") or obj.get("server_name") or obj.get("serverName") or "").strip()
            if not name:
                continue
            ckey = _canonical_server_key(name)
            s_url = _normalize_url(obj.get("url") or obj.get("base_url") or obj.get("baseUrl"))
            s_key = (obj.get("api_key") or obj.get("apiKey") or obj.get("key") or "").strip() or None
            raw_s_pol = obj.get("policy") or obj.get("permission_mode")
            s_pol = policy.normalize_policy(raw_s_pol, default=global_policy) if raw_s_pol else global_policy
            s_pol_src = src if raw_s_pol else global_policy_src

            s_install = obj.get("install_dir") or obj.get("install_dirs")
            if s_install:
                s_install_dirs = policy.parse_multi_value(s_install, SKILL_DIR, allow_comma_split=True)
                s_install_src = src
            else:
                s_install_dirs = list(install_dirs)
                s_install_src = install_dir_src

            s_timeout = timeout_sec
            s_timeout_src = timeout_source
            if obj.get("timeout_ms") is not None:
                try:
                    s_timeout = max(1.0, float(obj["timeout_ms"]) / 1000.0)
                    s_timeout_src = src
                except (ValueError, TypeError):
                    pass

            s_skip_tls = skip_tls
            s_tls_src = tls_source
            if obj.get("skip_tls_verify") is not None:
                s_skip_tls = _parse_bool(obj["skip_tls_verify"], skip_tls)
                s_tls_src = src

            s_l0_scripts = list(l0_scripts)
            if obj.get("l0_scripts"):
                s_l0_scripts.extend(policy.parse_multi_value(obj["l0_scripts"], SKILL_DIR, allow_comma_split=True))
            s_l0_cmds = list(l0_commands)
            if obj.get("l0_commands"):
                s_l0_cmds.extend(policy.parse_multi_value(obj["l0_commands"], SKILL_DIR, allow_comma_split=False))

            servers_by_key[ckey] = {
                "name": name,
                "base_url": s_url,
                "base_url_source": src if s_url else "unset",
                "api_key": s_key,
                "api_key_source": src if s_key else "unset",
                "policy": s_pol,
                "policy_source": s_pol_src,
                "timeout_sec": s_timeout,
                "timeout_source": s_timeout_src,
                "skip_tls_verify": s_skip_tls,
                "tls_source": s_tls_src,
                "install_dirs": s_install_dirs,
                "install_dirs_source": s_install_src,
                "l0_scripts": s_l0_scripts,
                "l0_commands": s_l0_cmds,
            }

    # 2. Apply named per-server vars from .env first, then process env (so env overrides .env)
    _apply_named_vars(servers_by_key, dotenv_values, env_label, defaults)
    _apply_named_vars(servers_by_key, dict(os.environ), "env", defaults)

    # 3. Single-server backwards compatibility (ONEPANEL_BASE_URL / ONEPANEL_API_KEY)
    single_url, single_url_src = _resolve_value(URL_ENV_KEYS, dotenv_values, env_label)
    single_key, single_key_src = _resolve_value(KEY_ENV_KEYS, dotenv_values, env_label)
    if single_url or single_key:
        if "default" not in servers_by_key:
            servers_by_key["default"] = {
                "name": "default",
                "base_url": _normalize_url(single_url),
                "base_url_source": single_url_src,
                "api_key": single_key,
                "api_key_source": single_key_src,
                "policy": global_policy,
                "policy_source": global_policy_src,
                "timeout_sec": timeout_sec,
                "timeout_source": timeout_source,
                "skip_tls_verify": skip_tls,
                "tls_source": tls_source,
                "install_dirs": list(install_dirs),
                "install_dirs_source": install_dir_src,
                "l0_scripts": list(l0_scripts),
                "l0_commands": list(l0_commands),
            }

    default_server, default_server_src = _resolve_value(DEFAULT_SERVER_KEYS, dotenv_values, env_label)

    return {
        "servers": servers_by_key,
        "default_server": default_server,
        "default_server_source": default_server_src,
        "global_policy": global_policy,
        "global_policy_source": global_policy_src,
        "install_dirs": install_dirs,
        "install_dirs_source": install_dir_src,
        "l0_scripts": l0_scripts,
        "l0_scripts_sources": script_sources or ["unset"],
        "l0_commands": l0_commands,
        "l0_commands_sources": cmd_sources or ["unset"],
        "env_file_path": str(target_env),
        "env_file_exists": target_env.is_file(),
    }


def resolve_server_config(
    env_file: Optional[Path] = None,
    server_name: Optional[str] = None,
) -> Tuple[Optional[Dict[str, Any]], Dict[str, Any], Optional[str]]:
    """Resolve the active server config. Returns (server_cfg, all_cfg, error_message)."""
    all_cfg = load_all_config(env_file)
    servers = all_cfg["servers"]

    if not servers:
        return None, all_cfg, (
            "No 1Panel server configured. Ask the user for a server name, URL, API key, and policy "
            "(strict / read-only / unrestricted), then set ONEPANEL_SERVERS (JSON array) or "
            "ONEPANEL_<NAME>_URL / ONEPANEL_<NAME>_API_KEY / ONEPANEL_<NAME>_POLICY in env or "
            f"{all_cfg['env_file_path']}."
        )

    target_name = server_name or all_cfg["default_server"]
    if target_name:
        ckey = _canonical_server_key(target_name)
        if ckey in servers:
            return servers[ckey], all_cfg, None
        available = [s["name"] for s in servers.values()]
        return None, all_cfg, (
            f"Server '{target_name}' not found. Configured servers: {', '.join(available)}."
        )

    if len(servers) == 1:
        only_srv = next(iter(servers.values()))
        return only_srv, all_cfg, None

    available = [s["name"] for s in servers.values()]
    return None, all_cfg, (
        f"Multiple servers configured ({', '.join(available)}) and ONEPANEL_DEFAULT_SERVER is unset. "
        f"Specify --server <NAME> (e.g. --server {available[0]}) or set ONEPANEL_DEFAULT_SERVER."
    )


def mask_secret(secret: Optional[str]) -> str:
    if not secret:
        return "<missing>"
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-4:]} (len={len(secret)})"


def generate_auth_headers(api_key: str, timestamp: Optional[int] = None) -> Dict[str, str]:
    ts = str(int(time.time()) if timestamp is None else int(timestamp))
    raw = f"1panel{api_key}{ts}".encode("utf-8")
    token = hashlib.md5(raw).hexdigest()
    return {
        "1Panel-Timestamp": ts,
        "1Panel-Token": token,
    }


def normalize_api_path(path: str, base_path: str = "/api/v2") -> str:
    p = path.strip()
    if not p.startswith("/"):
        p = "/" + p
    if not p.startswith(base_path + "/") and p != base_path:
        p = base_path.rstrip("/") + p
    return p


def substitute_path_params(path: str, path_params: Dict[str, str]) -> str:
    result = path
    for key, value in path_params.items():
        encoded = urllib.parse.quote(str(value), safe="")
        result = result.replace(f"{{{key}}}", encoded)
        result = re.sub(rf":{re.escape(key)}(?=/|$)", encoded, result)

    missing_braces = re.findall(r"\{([A-Za-z0-9_]+)\}", result)
    missing_colons = re.findall(r"(?<=/):([A-Za-z0-9_]+)(?=/|$)", result)
    missing = missing_braces + missing_colons
    if missing:
        raise ValueError(
            f"Missing required path parameter(s): {', '.join(missing)}. "
            f"Pass them via --path-param {missing[0]}=VALUE"
        )
    return result


def encode_multipart(
    fields: List[Tuple[str, str]],
    files: List[Tuple[str, Path]],
) -> Tuple[bytes, str]:
    boundary = f"----1PanelSkillBoundary{uuid.uuid4().hex}"
    chunks: List[bytes] = []

    for name, value in fields:
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")

    for name, file_path in files:
        if not file_path.is_file():
            raise FileNotFoundError(f"Upload file not found: {file_path}")
        ctype = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        data = file_path.read_bytes()
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(
            f'Content-Disposition: form-data; name="{name}"; filename="{file_path.name}"\r\n'.encode("utf-8")
        )
        chunks.append(f"Content-Type: {ctype}\r\n\r\n".encode("utf-8"))
        chunks.append(data)
        chunks.append(b"\r\n")

    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def load_openapi() -> Dict[str, Any]:
    if not OPENAPI_PATH.is_file():
        raise FileNotFoundError(f"OpenAPI spec not found at {OPENAPI_PATH}")
    return json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))


def resolve_schema(schema: Any, definitions: Dict[str, Any], depth: int = 0, seen: Optional[set] = None) -> Any:
    if seen is None:
        seen = set()
    if not isinstance(schema, dict):
        return schema
    if "$ref" in schema:
        ref_name = schema["$ref"].split("/")[-1]
        if ref_name in seen or depth > 4:
            return {"$ref": ref_name}
        target = definitions.get(ref_name)
        if not target:
            return {"$ref": ref_name}
        return resolve_schema(target, definitions, depth + 1, seen | {ref_name})

    out: Dict[str, Any] = {}
    for k, v in schema.items():
        if k == "properties" and isinstance(v, dict):
            out[k] = {pk: resolve_schema(pv, definitions, depth + 1, seen) for pk, pv in v.items()}
        elif k == "items" and isinstance(v, dict):
            out[k] = resolve_schema(v, definitions, depth + 1, seen)
        elif k == "allOf" and isinstance(v, list):
            out[k] = [resolve_schema(item, definitions, depth + 1, seen) for item in v]
        else:
            out[k] = v
    return out


def _parse_kv_list(items: Optional[List[str]]) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for raw in items or []:
        if "=" not in raw:
            raise ValueError(f"Expected KEY=VALUE format, got: {raw}")
        k, v = raw.split("=", 1)
        out.append((k, v))
    return out


def _parse_body_for_policy(args: argparse.Namespace) -> Tuple[Any, List[Tuple[str, str]]]:
    form_fields = _parse_kv_list(getattr(args, "form", None))
    body_obj = None
    if getattr(args, "data_file", None):
        body_obj = json.loads(Path(args.data_file).read_text(encoding="utf-8"))
    elif getattr(args, "data", None) is not None:
        body_obj = json.loads(args.data)
    return body_obj, form_fields


def cmd_servers(args: argparse.Namespace) -> int:
    all_cfg = load_all_config(Path(args.env_file) if args.env_file else None)
    def_key = _canonical_server_key(all_cfg["default_server"]) if all_cfg["default_server"] else None
    servers_out = []
    for ckey, s in all_cfg["servers"].items():
        servers_out.append(
            {
                "name": s["name"],
                "is_default": (ckey == def_key) or (len(all_cfg["servers"]) == 1 and def_key is None),
                "ready": bool(s["base_url"] and s["api_key"]),
                "base_url": s["base_url"] or "<missing>",
                "base_url_source": s["base_url_source"],
                "api_key": mask_secret(s["api_key"]),
                "api_key_source": s["api_key_source"],
                "policy": s["policy"],
                "policy_source": s["policy_source"],
                "install_dirs": s["install_dirs"],
            }
        )
    print(
        json.dumps(
            {
                "total_servers": len(servers_out),
                "default_server": all_cfg["default_server"],
                "servers": servers_out,
                "fallback_env_file": all_cfg["env_file_path"],
                "fallback_env_exists": all_cfg["env_file_exists"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if servers_out else 2


def cmd_config_check(args: argparse.Namespace) -> int:
    srv, all_cfg, err = resolve_server_config(
        env_file=Path(args.env_file) if args.env_file else None,
        server_name=getattr(args, "server", None),
    )
    if err or srv is None:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": err,
                    "configured_servers": [s["name"] for s in all_cfg["servers"].values()],
                    "fallback_env_file": all_cfg["env_file_path"],
                    "fallback_env_exists": all_cfg["env_file_exists"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2

    ok = bool(srv["base_url"] and srv["api_key"])
    result = {
        "ok": ok,
        "server": srv["name"],
        "total_servers": len(all_cfg["servers"]),
        "base_url": srv["base_url"] or "<missing>",
        "base_url_source": srv["base_url_source"],
        "api_key": mask_secret(srv["api_key"]),
        "api_key_source": srv["api_key_source"],
        "policy": srv["policy"],
        "policy_source": srv["policy_source"],
        "timeout_sec": srv["timeout_sec"],
        "timeout_source": srv["timeout_source"],
        "skip_tls_verify": srv["skip_tls_verify"],
        "tls_source": srv["tls_source"],
        "protected_install_dirs": srv["install_dirs"],
        "protected_install_dirs_source": srv["install_dirs_source"],
        "l0_scripts_count": len(srv["l0_scripts"]),
        "l0_scripts": srv["l0_scripts"],
        "l0_scripts_sources": all_cfg["l0_scripts_sources"],
        "l0_commands_count": len(srv["l0_commands"]),
        "l0_commands_preview": [
            (c[:80] + "...") if len(c) > 80 else c for c in srv["l0_commands"]
        ],
        "l0_commands_sources": all_cfg["l0_commands_sources"],
        "fallback_env_file": all_cfg["env_file_path"],
        "fallback_env_exists": all_cfg["env_file_exists"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 2


def cmd_policy_check(args: argparse.Namespace) -> int:
    srv, all_cfg, err = resolve_server_config(
        env_file=Path(args.env_file) if args.env_file else None,
        server_name=getattr(args, "server", None),
    )
    install_dirs = srv["install_dirs"] if srv else all_cfg["install_dirs"]
    l0_scripts = srv["l0_scripts"] if srv else all_cfg["l0_scripts"]
    l0_commands = srv["l0_commands"] if srv else all_cfg["l0_commands"]
    active_policy = srv["policy"] if srv else all_cfg["global_policy"]

    body_obj, form_fields = _parse_body_for_policy(args)
    verdict = policy.classify_request(
        method=args.method,
        path=args.path,
        body=body_obj,
        form_fields=form_fields,
        install_dirs=install_dirs,
        l0_scripts=l0_scripts,
        l0_commands=l0_commands,
        script_ref=getattr(args, "script_ref", None),
    )
    verdict["server"] = srv["name"] if srv else "<global>"
    verdict["policy"] = active_policy
    verdict["allowed_in_read_entrypoint"] = verdict["tier"] == "L0"
    print(json.dumps(verdict, ensure_ascii=False, indent=2))
    return 0


def cmd_sign(args: argparse.Namespace) -> int:
    srv, _all_cfg, err = resolve_server_config(
        env_file=Path(args.env_file) if args.env_file else None,
        server_name=getattr(args, "server", None),
    )
    if err or not srv or not srv["api_key"]:
        print(f"Error: {err or 'API key not configured.'}", file=sys.stderr)
        return 2
    headers = generate_auth_headers(srv["api_key"], timestamp=args.timestamp)
    print(json.dumps({"server": srv["name"], "headers": headers, "source": srv["api_key_source"]}, ensure_ascii=False, indent=2))
    return 0


def cmd_tags(args: argparse.Namespace) -> int:
    spec = load_openapi()
    counts: Dict[str, int] = {}
    for _path, methods in spec.get("paths", {}).items():
        for m, op in methods.items():
            if m.lower() not in ("get", "post", "put", "delete", "patch"):
                continue
            tags = op.get("tags") or ["Untagged"]
            for t in tags:
                counts[t] = counts.get(t, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    print(json.dumps({"total_tags": len(ordered), "tags": [{"tag": k, "operations": v} for k, v in ordered]}, ensure_ascii=False, indent=2))
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    spec = load_openapi()
    query = (args.query or "").strip().lower()
    tag_filter = (args.tag or "").strip().lower()
    method_filter = (args.method or "").strip().upper()
    tier_filter = (getattr(args, "tier", None) or "").strip().upper()
    matches = []

    for path, methods in spec.get("paths", {}).items():
        for m, op in methods.items():
            method = m.upper()
            if method not in ("GET", "POST", "PUT", "DELETE", "PATCH"):
                continue
            if method_filter and method != method_filter:
                continue
            tags = op.get("tags") or ["Untagged"]
            if tag_filter and not any(tag_filter in t.lower() for t in tags):
                continue
            summary = op.get("summary", "")
            desc = op.get("description", "")
            haystack = f"{method} {path} {' '.join(tags)} {summary} {desc}".lower()
            if query and not all(tok in haystack for tok in query.split()):
                continue
            verdict = policy.classify_request(method, path)
            if tier_filter and verdict["tier"] != tier_filter:
                continue
            matches.append(
                {
                    "method": method,
                    "path": path,
                    "tier": verdict["tier"],
                    "tags": tags,
                    "summary": summary,
                }
            )

    matches.sort(key=lambda x: (x["path"], x["method"]))
    total = len(matches)
    if args.limit > 0:
        matches = matches[: args.limit]
    print(json.dumps({"total_matches": total, "shown": len(matches), "results": matches}, ensure_ascii=False, indent=2))
    return 0


def cmd_describe(args: argparse.Namespace) -> int:
    spec = load_openapi()
    method = args.method.upper()
    req_path = args.path.strip()
    if req_path.startswith("/api/v2/"):
        req_path = req_path[len("/api/v2"):]
    if not req_path.startswith("/"):
        req_path = "/" + req_path

    paths = spec.get("paths", {})
    item = paths.get(req_path)
    if not item or method.lower() not in item:
        print(f"Error: Operation not found: {method} {req_path}", file=sys.stderr)
        return 1

    op = item[method.lower()]
    defs = spec.get("definitions", {})
    params_out = []
    for pr in op.get("parameters", []):
        entry = {
            "name": pr.get("name"),
            "in": pr.get("in"),
            "required": bool(pr.get("required", False)),
            "description": pr.get("description", ""),
        }
        if "type" in pr:
            entry["type"] = pr["type"]
        if "schema" in pr:
            entry["schema"] = resolve_schema(pr["schema"], defs)
        params_out.append(entry)

    responses_out = {}
    for code, resp in op.get("responses", {}).items():
        r_entry: Dict[str, Any] = {"description": resp.get("description", "")}
        if "schema" in resp:
            r_entry["schema"] = resolve_schema(resp["schema"], defs)
        responses_out[code] = r_entry

    verdict = policy.classify_request(method, req_path)
    detail = {
        "method": method,
        "path": req_path,
        "full_path": normalize_api_path(req_path, spec.get("basePath", "/api/v2")),
        "default_tier": verdict["tier"],
        "tier_reason": verdict["reason"],
        "tags": op.get("tags") or ["Untagged"],
        "summary": op.get("summary", ""),
        "description": op.get("description", ""),
        "consumes": op.get("consumes", []),
        "produces": op.get("produces", []),
        "parameters": params_out,
        "responses": responses_out,
    }
    print(json.dumps(detail, ensure_ascii=False, indent=2))
    return 0


def execute_call(args: argparse.Namespace, entrypoint: str = "client") -> int:
    srv, _all_cfg, err = resolve_server_config(
        env_file=Path(args.env_file) if args.env_file else None,
        server_name=getattr(args, "server", None),
    )
    if err or srv is None:
        print(json.dumps({"ok": False, "code": "SERVER_CONFIG_ERROR", "error": err}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2
    if not srv["base_url"]:
        print(f"Error: URL is not configured for server '{srv['name']}'.", file=sys.stderr)
        return 2
    if not srv["api_key"] and not args.no_auth:
        print(f"Error: API key is not configured for server '{srv['name']}'.", file=sys.stderr)
        return 2

    method = args.method.upper()
    path_params = dict(_parse_kv_list(args.path_param))
    substituted_path = substitute_path_params(args.path, path_params)
    full_path = normalize_api_path(substituted_path)
    query_pairs = _parse_kv_list(args.query)
    url = f"{srv['base_url']}{full_path}"
    if query_pairs:
        url = f"{url}?{urllib.parse.urlencode(query_pairs)}"

    headers: Dict[str, str] = {"Accept": "application/json"}
    if not args.no_auth:
        headers.update(generate_auth_headers(srv["api_key"]))
    for k, v in _parse_kv_list(args.header):
        headers[k] = v

    body_bytes: Optional[bytes] = None
    body_preview: Any = None
    body_obj: Any = None
    form_fields: List[Tuple[str, str]] = []

    if args.file or args.form:
        form_fields = _parse_kv_list(args.form)
        file_fields: List[Tuple[str, Path]] = []
        for raw in args.file or []:
            if "=" not in raw:
                raise ValueError(f"Expected FIELD=@PATH or FIELD=PATH for --file, got: {raw}")
            field, fpath = raw.split("=", 1)
            fpath = fpath[1:] if fpath.startswith("@") else fpath
            file_fields.append((field, Path(fpath)))
        body_bytes, content_type = encode_multipart(form_fields, file_fields)
        headers["Content-Type"] = content_type
        body_preview = {
            "multipart_fields": dict(form_fields),
            "multipart_files": {k: str(v) for k, v in file_fields},
        }
    elif args.data_file:
        body_obj = json.loads(Path(args.data_file).read_text(encoding="utf-8"))
        body_bytes = json.dumps(body_obj, ensure_ascii=False).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
        body_preview = body_obj
    elif args.data is not None:
        body_obj = json.loads(args.data)
        body_bytes = json.dumps(body_obj, ensure_ascii=False).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
        body_preview = body_obj

    verdict = policy.classify_request(
        method=method,
        path=substituted_path,
        body=body_obj,
        form_fields=form_fields,
        install_dirs=srv["install_dirs"],
        l0_scripts=srv["l0_scripts"],
        l0_commands=srv["l0_commands"],
        script_ref=getattr(args, "script_ref", None),
    )
    tier = verdict["tier"]
    active_policy = srv["policy"]

    safe_headers = dict(headers)
    if "1Panel-Token" in safe_headers:
        safe_headers["1Panel-Token"] = mask_secret(safe_headers["1Panel-Token"])

    request_preview = {
        "server": srv["name"],
        "method": method,
        "url": url,
        "headers": safe_headers,
        "body": body_preview,
        "tier": tier,
        "tier_category": verdict["category"],
        "tier_reason": verdict["reason"],
        "promoted_by": verdict["promoted_by"],
        "policy": active_policy,
        "entrypoint": entrypoint,
    }

    if args.dry_run:
        request_preview["dry_run"] = True
        request_preview["config_sources"] = {
            "base_url": srv["base_url_source"],
            "api_key": srv["api_key_source"],
            "policy": srv["policy_source"],
        }
        print(json.dumps(request_preview, ensure_ascii=False, indent=2))
        return 0

    # --- Hard Permission Gate ---
    if entrypoint == "read" and tier != "L0":
        flag_needed = "--approve-l2" if tier == "L2" else "--approve"
        print(
            json.dumps(
                {
                    "ok": False,
                    "code": "READ_ENTRYPOINT_BLOCKED",
                    "server": srv["name"],
                    "tier": tier,
                    "policy": active_policy,
                    "reason": verdict["reason"],
                    "next_step": (
                        f"This is a {tier} operation on server '{srv['name']}' and is blocked in onepanel_read.py. "
                        f"Ask the user for explicit authorization, then run scripts/onepanel_write.py --server {srv['name']} "
                        f"with {flag_needed}."
                    ),
                    "request_preview": request_preview,
                },
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 3

    if tier in ("L1", "L2"):
        if active_policy == "read-only":
            print(
                json.dumps(
                    {
                        "ok": False,
                        "code": "POLICY_READ_ONLY",
                        "server": srv["name"],
                        "tier": tier,
                        "policy": active_policy,
                        "reason": (
                            f"Server '{srv['name']}' has policy 'read-only'; "
                            f"{tier} operation is blocked. ({verdict['reason']})"
                        ),
                        "request_preview": request_preview,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                file=sys.stderr,
            )
            return 3

        if active_policy == "strict":
            approve_l1 = bool(getattr(args, "approve", False))
            approve_l2 = bool(getattr(args, "approve_l2", False))
            if tier == "L1" and not (approve_l1 or approve_l2):
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "code": "APPROVAL_REQUIRED",
                            "server": srv["name"],
                            "tier": "L1",
                            "policy": active_policy,
                            "reason": verdict["reason"],
                            "next_step": (
                                f"Present target server '{srv['name']}' and payload to the user for confirmation, "
                                f"then re-run scripts/onepanel_write.py --server {srv['name']} ... --approve."
                            ),
                            "request_preview": request_preview,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    file=sys.stderr,
                )
                return 3
            if tier == "L2" and not approve_l2:
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "code": "L2_APPROVAL_REQUIRED",
                            "server": srv["name"],
                            "tier": "L2",
                            "policy": active_policy,
                            "reason": verdict["reason"],
                            "next_step": (
                                f"HIGH-RISK L2 OPERATION on server '{srv['name']}'. Clearly warn the user of the exact impact, "
                                f"obtain explicit authorization, then re-run scripts/onepanel_write.py --server {srv['name']} ... --approve-l2."
                            ),
                            "request_preview": request_preview,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    file=sys.stderr,
                )
                return 3

    ssl_ctx = None
    if url.startswith("https://") and srv["skip_tls_verify"]:
        ssl_ctx = ssl._create_unverified_context()

    req = urllib.request.Request(url=url, data=body_bytes, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=srv["timeout_sec"], context=ssl_ctx) as resp:
            resp_bytes = resp.read()
            status_code = resp.getcode()
            resp_ctype = resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_body)
        except Exception:
            err_json = err_body
        print(
            json.dumps(
                {"ok": False, "server": srv["name"], "http_status": e.code, "tier": tier, "error": err_json},
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1
    except urllib.error.URLError as e:
        print(
            json.dumps(
                {"ok": False, "server": srv["name"], "tier": tier, "error": f"Connection failed: {e.reason}"},
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(resp_bytes)
        print(
            json.dumps(
                {
                    "ok": True,
                    "server": srv["name"],
                    "http_status": status_code,
                    "tier": tier,
                    "saved_to": str(out_path),
                    "bytes": len(resp_bytes),
                    "content_type": resp_ctype,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    text = resp_bytes.decode("utf-8", errors="replace")
    try:
        parsed_resp = json.loads(text)
        print(json.dumps(parsed_resp, ensure_ascii=False, indent=2))
    except Exception:
        print(text)
    return 0


def add_common_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--env-file", help="Optional custom .env file path (defaults to <skill_dir>/.env).")
    parser.add_argument("--server", "--profile", dest="server", help="Target server name (from ONEPANEL_SERVERS or ONEPANEL_<NAME>_*).")


def add_call_arguments(p_call: argparse.ArgumentParser, include_approval_flags: bool = True) -> None:
    p_call.add_argument("method", help="HTTP method (GET, POST, DELETE).")
    p_call.add_argument("path", help="Endpoint path (e.g. /dashboard/base/os or /websites/:id).")
    p_call.add_argument("--data", help="JSON request body string.")
    p_call.add_argument("--data-file", help="Path to a JSON file for the request body.")
    p_call.add_argument("--path-param", action="append", help="Path parameter KEY=VALUE (repeatable).")
    p_call.add_argument("--query", action="append", help="Query parameter KEY=VALUE (repeatable).")
    p_call.add_argument("--header", action="append", help="Extra HTTP header KEY=VALUE (repeatable).")
    p_call.add_argument("--form", action="append", help="Multipart form field KEY=VALUE (repeatable).")
    p_call.add_argument("--file", action="append", help="Multipart file FIELD=@PATH (repeatable).")
    p_call.add_argument("--script-ref", help="Optional script name/ID/path to match against ONEPANEL_L0_SCRIPTS.")
    p_call.add_argument("--out", help="Save raw/binary response body to this file path.")
    p_call.add_argument("--no-auth", action="store_true", help="Skip 1Panel-Token headers (for public endpoints).")
    p_call.add_argument("--dry-run", action="store_true", help="Print the prepared request and permission tier without sending.")
    if include_approval_flags:
        p_call.add_argument("--approve", action="store_true", help="Explicit user approval flag for L1 mutations.")
        p_call.add_argument("--approve-l2", action="store_true", help="Explicit high-risk approval flag for L2 operations.")


def add_policy_check_arguments(p_pol: argparse.ArgumentParser) -> None:
    p_pol.add_argument("method", help="HTTP method (GET, POST, DELETE).")
    p_pol.add_argument("path", help="Endpoint path.")
    p_pol.add_argument("--data", help="JSON request body string.")
    p_pol.add_argument("--data-file", help="Path to a JSON file for the request body.")
    p_pol.add_argument("--form", action="append", help="Multipart form field KEY=VALUE.")
    p_pol.add_argument("--script-ref", help="Optional script name/ID/path to test against ONEPANEL_L0_SCRIPTS.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="onepanel_client.py",
        description="1Panel v2 Multi-Server API unified client (prefer onepanel_read.py for L0 and onepanel_write.py for L1/L2).",
    )
    add_common_flags(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("servers", help="List all configured 1Panel servers, policies, and credential sources.")
    sub.add_parser("config-check", help="Inspect active server config, policy, and L0 allowlists.")

    p_pol = sub.add_parser("policy-check", help="Evaluate the permission tier (L0/L1/L2) for a request.")
    add_policy_check_arguments(p_pol)

    p_sign = sub.add_parser("sign", help="Generate current 1Panel-Timestamp and 1Panel-Token headers.")
    p_sign.add_argument("--timestamp", type=int, help="Optional fixed Unix timestamp for testing.")

    sub.add_parser("tags", help="List all 52 API tags and operation counts.")

    p_search = sub.add_parser("search", help="Search all 614 1Panel v2 endpoints by keyword/tag/method/tier.")
    p_search.add_argument("query", nargs="?", default="", help="Space-separated keywords to match.")
    p_search.add_argument("--tag", help="Filter by tag substring (e.g. Container, Website, AI).")
    p_search.add_argument("--method", help="Filter by HTTP method (GET, POST, DELETE).")
    p_search.add_argument("--tier", choices=["L0", "L1", "L2"], help="Filter by default permission tier.")
    p_search.add_argument("--limit", type=int, default=30, help="Max results to display (0 = unlimited).")

    p_desc = sub.add_parser("describe", help="Show full parameters, resolved schemas, and default tier for an endpoint.")
    p_desc.add_argument("method", help="HTTP method (GET, POST, DELETE).")
    p_desc.add_argument("path", help="Endpoint path (with or without /api/v2 prefix).")

    p_call = sub.add_parser("call", help="Execute a signed 1Panel v2 API request with permission gating.")
    add_call_arguments(p_call, include_approval_flags=True)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "servers": cmd_servers,
        "config-check": cmd_config_check,
        "policy-check": cmd_policy_check,
        "sign": cmd_sign,
        "tags": cmd_tags,
        "search": cmd_search,
        "describe": cmd_describe,
        "call": lambda a: execute_call(a, entrypoint="client"),
    }
    try:
        return handlers[args.command](args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
