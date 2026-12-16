#!/usr/bin/env python3
"""Tiered permission classification engine for 1Panel v2 API Skill.

Policies (configurable per server or globally):
  - strict       (default; aliases: standard, 严格):
                 L0 auto-runs; L1 requires `--approve`; L2 requires `--approve-l2`.
  - read-only    (aliases: readonly, ro, 只读):
                 Only L0 allowed; all L1/L2 mutations are blocked.
  - unrestricted (aliases: full, unlimited, 无限制):
                 L0/L1/L2 execute without extra approval flags (in onepanel_write.py / client.py).

Tiers:
  - L0: Safe read-only operations + user-promoted ONEPANEL_L0_SCRIPTS / ONEPANEL_L0_COMMANDS.
        Allowed in `onepanel_read.py` (auto-executable).
  - L1: Standard state-changing mutations.
  - L2: High-risk / destructive / security-critical operations, INCLUDING any file
        modification or deletion targeting paths inside ONEPANEL_INSTALL_DIR (default: /opt/1panel).
"""

from __future__ import annotations

import base64
import json
import os
import posixpath
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

POLICY_ALIASES = {
    "strict": "strict",
    "standard": "strict",
    "严格": "strict",
    "read-only": "read-only",
    "readonly": "read-only",
    "read_only": "read-only",
    "ro": "read-only",
    "只读": "read-only",
    "unrestricted": "unrestricted",
    "full": "unrestricted",
    "unlimited": "unrestricted",
    "无限制": "unrestricted",
}

FILE_MUTATION_PATHS = {
    "/files",
    "/files/save",
    "/files/del",
    "/files/batch/del",
    "/files/rename",
    "/files/move",
    "/files/mode",
    "/files/owner",
    "/files/batch/role",
    "/files/upload",
    "/files/chunkupload",
    "/files/compress",
    "/files/decompress",
    "/files/convert",
    "/files/wget",
    "/files/recycle/clear",
    "/files/recycle/reduce",
}

FILE_PATH_KEYS = (
    "path",
    "paths",
    "oldName",
    "newName",
    "oldPaths",
    "newPath",
    "coverPaths",
    "dst",
    "files",
    "from",
    "inputFile",
)

READ_ONLY_EXACT_PATHS = {
    "/files/search",
    "/files/content",
    "/files/preview",
    "/files/read",
    "/files/tree",
    "/files/size",
    "/files/depth/size",
    "/files/check",
    "/files/batch/check",
    "/files/remarks",
    "/files/mount",
    "/files/user/group",
    "/files/chunkdownload",
    "/files/favorite/search",
    "/files/recycle/search",
    "/files/upload/search",
    "/files/convert/log",
    "/cronjobs/load/info",
    "/cronjobs/next",
    "/cronjobs/records/log",
    "/cronjobs/search",
    "/cronjobs/search/records",
    "/core/commands/search",
    "/core/commands/export",
    "/core/script/search",
    "/runtimes/node/modules",
    "/runtimes/node/package",
    "/runtimes/php/file",
}

READ_ONLY_SUFFIXES = (
    "/search",
    "/list",
    "/info",
    "/detail",
    "/details",
    "/status",
    "/stats",
    "/log",
    "/logs",
    "/preview",
    "/tree",
    "/size",
    "/check",
    "/options",
    "/count",
    "/inspect",
    "/export",
    "/load",
    "/next",
    "/metrics",
    "/top",
    "/current",
    "/base",
)

L2_PATH_TOKENS = (
    "/del",
    "/delete",
    "/remove",
    "/clean",
    "/clear",
    "/prune",
    "/uninstall",
    "/drop",
    "/reset",
    "/reboot",
    "/shutdown",
    "/power",
    "/format",
    "/umount",
    "/kill",
    "/restore",
    "/recover",
    "/rollback",
    "/upgrade",
)

L2_SECURITY_PREFIXES = (
    "/hosts/firewall",
    "/hosts/ssh",
    "/toolbox/fail2ban",
    "/core/settings/password",
    "/core/settings/mfa",
    "/core/settings/api",
    "/core/settings/expired",
    "/core/settings/port",
    "/core/settings/bind",
    "/core/settings/ssl",
    "/core/settings/proxy",
    "/settings/snapshot/recover",
)

SCRIPT_PROMOTABLE_PREFIXES = (
    "/core/script",
    "/cronjobs/handle",
    "/websites/exec/composer",
    "/toolbox/clam/handle",
)

COMMAND_PROMOTABLE_PREFIXES = (
    "/core/commands",
    "/cronjobs",
    "/containers/exec",
    "/hosts/command",
)


def normalize_policy(raw: Optional[str], default: str = "strict") -> str:
    if not raw or not str(raw).strip():
        return default
    return POLICY_ALIASES.get(str(raw).strip().lower(), default)


def normalize_multiline_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def _decode_maybe_base64(item: str) -> str:
    s = item.strip()
    if s.startswith("base64:"):
        raw_b64 = s[len("base64:"):].strip()
        return base64.b64decode(raw_b64).decode("utf-8")
    return item


def _load_external_list(file_ref: str, skill_dir: Path) -> List[str]:
    p = Path(file_ref)
    if not p.is_absolute():
        p = skill_dir / p
    if not p.is_file():
        return []
    text = p.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if text.startswith("["):
        parsed = json.loads(text)
        return [_decode_maybe_base64(str(x)) for x in parsed if str(x).strip()]
    return [_decode_maybe_base64(line) for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def parse_multi_value(
    raw_value: Any,
    skill_dir: Path,
    indexed_values: Optional[List[str]] = None,
    allow_comma_split: bool = True,
) -> List[str]:
    results: List[str] = []

    if isinstance(raw_value, list):
        for item in raw_value:
            val = _decode_maybe_base64(str(item))
            if val.strip():
                results.append(val)
    elif isinstance(raw_value, str) and raw_value.strip() != "":
        s = raw_value.strip()
        if s.startswith("@"):
            results.extend(_load_external_list(s[1:].strip(), skill_dir))
        elif s.startswith("["):
            try:
                parsed = json.loads(s)
                if isinstance(parsed, list):
                    for item in parsed:
                        val = _decode_maybe_base64(str(item))
                        if val.strip():
                            results.append(val)
            except json.JSONDecodeError:
                results.append(_decode_maybe_base64(s))
        elif "\n---\n" in s:
            for block in s.split("\n---\n"):
                val = _decode_maybe_base64(block)
                if val.strip():
                    results.append(val)
        elif allow_comma_split and "\n" not in s and ("," in s or ";" in s):
            for part in re.split(r"[,;]", s):
                val = _decode_maybe_base64(part.strip())
                if val.strip():
                    results.append(val)
        elif allow_comma_split and "\n" in s:
            for line in s.splitlines():
                val = _decode_maybe_base64(line.strip())
                if val.strip():
                    results.append(val)
        else:
            val = _decode_maybe_base64(s)
            if val.strip():
                results.append(val)

    for iv in indexed_values or []:
        val = _decode_maybe_base64(iv)
        if val.strip():
            results.append(val)

    seen = set()
    unique: List[str] = []
    for item in results:
        norm = normalize_multiline_text(item)
        if norm and norm not in seen:
            seen.add(norm)
            unique.append(norm)
    return unique


def collect_indexed_vars(prefix: str, dotenv_values: Dict[str, str]) -> Tuple[List[str], List[str]]:
    pattern = re.compile(rf"^{re.escape(prefix)}_(\d+)$", re.IGNORECASE)
    env_map: Dict[int, Tuple[str, str]] = {}
    dot_map: Dict[int, Tuple[str, str]] = {}

    for k, v in dotenv_values.items():
        m = pattern.match(k)
        if m and v.strip():
            dot_map[int(m.group(1))] = (k, v)
    for k, v in os.environ.items():
        m = pattern.match(k)
        if m and v.strip():
            env_map[int(m.group(1))] = (k, v)

    values: List[str] = []
    sources: List[str] = []
    for idx in sorted(set(env_map) | set(dot_map)):
        if idx in env_map:
            k, v = env_map[idx]
            values.append(v)
            sources.append(f"env:{k}")
        else:
            k, v = dot_map[idx]
            values.append(v)
            sources.append(f".env:{k}")
    return values, sources


def _normalize_posix_path(p: str) -> str:
    cleaned = p.strip().replace("\\", "/")
    if not cleaned:
        return ""
    return posixpath.normpath(cleaned)


def _extract_file_paths(body: Any, form_fields: Optional[Sequence[Tuple[str, str]]] = None) -> List[str]:
    found: List[str] = []

    def _walk(obj: Any) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FILE_PATH_KEYS:
                    if isinstance(v, str) and v.strip():
                        found.append(v.strip())
                    elif isinstance(v, list):
                        for item in v:
                            if isinstance(item, str) and item.strip():
                                found.append(item.strip())
                elif isinstance(v, (dict, list)):
                    _walk(v)
        elif isinstance(obj, list):
            for item in obj:
                _walk(item)

    if body is not None:
        _walk(body)
    for k, v in form_fields or []:
        if k in FILE_PATH_KEYS and v.strip():
            found.append(v.strip())
    return found


def check_install_dir_protected(
    api_path: str,
    body: Any,
    form_fields: Optional[Sequence[Tuple[str, str]]],
    install_dirs: Sequence[str],
) -> Optional[Tuple[str, str]]:
    if api_path not in FILE_MUTATION_PATHS:
        return None
    norm_bases = [_normalize_posix_path(d) for d in install_dirs if d.strip()]
    norm_bases = [b for b in norm_bases if b and b != "/"]
    if not norm_bases:
        return None

    targets = _extract_file_paths(body, form_fields)
    for raw_target in targets:
        nt = _normalize_posix_path(raw_target)
        for base in norm_bases:
            if nt == base or nt.startswith(base + "/"):
                return raw_target, base
    return None


def _strip_api_prefix(path: str) -> str:
    p = path.strip()
    if not p.startswith("/"):
        p = "/" + p
    if p.startswith("/api/v2/"):
        p = p[len("/api/v2"):]
    return p.rstrip("/") or "/"


def _extract_candidates(body: Any, keys: Sequence[str]) -> List[str]:
    out: List[str] = []
    if isinstance(body, dict):
        for k in keys:
            v = body.get(k)
            if v is not None and str(v).strip() != "":
                out.append(normalize_multiline_text(str(v)))
    return out


def classify_request(
    method: str,
    path: str,
    body: Any = None,
    form_fields: Optional[Sequence[Tuple[str, str]]] = None,
    install_dirs: Sequence[str] = ("/opt/1panel",),
    l0_scripts: Sequence[str] = (),
    l0_commands: Sequence[str] = (),
    script_ref: Optional[str] = None,
) -> Dict[str, Any]:
    m = method.upper()
    clean_path = _strip_api_prefix(path)
    lower_path = clean_path.lower()

    # 1. Hard Rule: Modifying or deleting files inside 1Panel installation directory -> ALWAYS L2
    protected_hit = check_install_dir_protected(lower_path, body, form_fields, install_dirs)
    if protected_hit:
        target, base = protected_hit
        return {
            "tier": "L2",
            "category": "install_dir_file_mutation",
            "reason": (
                f"Modifying or deleting file '{target}' inside 1Panel installation directory "
                f"'{base}' is strictly classified as L2."
            ),
            "promoted_by": None,
        }

    # 2. Hard Rule: Destructive delete/clean/uninstall endpoints are never promoted to L0
    is_destructive = m == "DELETE" or any(tok in lower_path for tok in L2_PATH_TOKENS)

    # 3. Check user-promoted L0 Scripts / Commands (only for non-destructive operations)
    if not is_destructive:
        l0_script_set = {normalize_multiline_text(s) for s in l0_scripts if s.strip()}
        l0_cmd_set = {normalize_multiline_text(c) for c in l0_commands if c.strip()}

        if l0_script_set and any(lower_path.startswith(pref) for pref in SCRIPT_PROMOTABLE_PREFIXES):
            candidates = _extract_candidates(body, ("script", "scriptName", "scriptID", "name", "id", "path"))
            if script_ref:
                candidates.append(normalize_multiline_text(script_ref))
            for cand in candidates:
                if cand in l0_script_set or posixpath.basename(cand) in l0_script_set:
                    return {
                        "tier": "L0",
                        "category": "promoted_l0_script",
                        "reason": f"Promoted to L0 via ONEPANEL_L0_SCRIPTS match: '{cand}'.",
                        "promoted_by": "ONEPANEL_L0_SCRIPTS",
                    }

        if l0_cmd_set and any(lower_path.startswith(pref) for pref in COMMAND_PROMOTABLE_PREFIXES):
            candidates = _extract_candidates(body, ("command", "cmd", "script", "name", "id"))
            for cand in candidates:
                if cand in l0_cmd_set:
                    return {
                        "tier": "L0",
                        "category": "promoted_l0_command",
                        "reason": "Promoted to L0 via exact normalized match in ONEPANEL_L0_COMMANDS.",
                        "promoted_by": "ONEPANEL_L0_COMMANDS",
                    }

    # 4. Read-only classification -> L0
    if m == "GET":
        return {
            "tier": "L0",
            "category": "read_only_get",
            "reason": f"GET {clean_path} is a read-only operation.",
            "promoted_by": None,
        }

    if m == "POST" and (
        lower_path in READ_ONLY_EXACT_PATHS
        or any(lower_path.endswith(suf) for suf in READ_ONLY_SUFFIXES)
    ):
        return {
            "tier": "L0",
            "category": "read_only_post",
            "reason": f"POST {clean_path} is a read-only query/inspection operation.",
            "promoted_by": None,
        }

    # 5. High-risk / destructive / security-critical -> L2
    if is_destructive:
        return {
            "tier": "L2",
            "category": "destructive_operation",
            "reason": f"{m} {clean_path} matches high-risk/destructive operation rules.",
            "promoted_by": None,
        }

    if any(lower_path.startswith(pref) for pref in L2_SECURITY_PREFIXES):
        return {
            "tier": "L2",
            "category": "security_critical_mutation",
            "reason": f"{m} {clean_path} modifies security-critical system configuration.",
            "promoted_by": None,
        }

    # 6. Default for all other state-changing operations -> L1
    return {
        "tier": "L1",
        "category": "standard_mutation",
        "reason": f"{m} {clean_path} is a state-changing operation requiring standard confirmation.",
        "promoted_by": None,
    }
