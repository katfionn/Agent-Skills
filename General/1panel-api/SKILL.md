---
name: 1panel-api
description: Interact with and manage one or multiple 1Panel v2 Linux servers via the complete 1Panel v2 OpenAPI (614 endpoints across 52 tags) with multi-server JSON/env profiles, per-server policies (strict, read-only, unrestricted), three-tier permission control (L0/L1/L2), split read/write CLI entrypoints, 1Panel installation directory L2 protection, and L0 script/multiline command allowlists. Use when the user asks to configure, inspect, query, deploy, back up, troubleshoot, or automate any 1Panel v2 server resource or API endpoint.
---

# 1Panel v2 Multi-Server API Skill

Manage one or multiple 1Panel v2 Linux servers through a zero-dependency Python 3 client covering all 614 endpoints from the 1Panel v2.0 OpenAPI specification. Compatible with all standard Agent runtimes (Claude Code, Codex, Cursor, Antigravity, Qoder, Trae, ChatGPT, Grok, Manus, OpenHands, FastGPT, Dot, Rakazo, etc.).

## Guided Multi-Server Onboarding (When Unconfigured)

Always check configured servers first:

```bash
python3 scripts/onepanel_read.py servers
```

If no server is configured (or the user asks to add a new server), guide the user step by step:

1. Ask for the **server name** first (e.g. `prod`, `dev`, `hk-01`).
2. Ask for the server's **URL** (e.g. `https://panel.example.com:9999`), **API Key** (from 1Panel `Settings -> API Interface`), and **policy**:
   - `strict` (default / 严格): L0 auto-runs; L1 requires `--approve`; L2 requires `--approve-l2`.
   - `read-only` (只读): Only L0 allowed; all L1/L2 mutations blocked.
   - `unrestricted` (无限制): L0/L1/L2 execute without extra approval flags.
3. Optionally ask if they want to customize `ONEPANEL_INSTALL_DIR` (default `/opt/1panel`) or add L0 allowlisted scripts (`ONEPANEL_L0_SCRIPTS`) / commands (`ONEPANEL_L0_COMMANDS`).
4. Help them save the config either as environment variables or in `<skill_dir>/.env` (process env always takes priority over `.env`). Never print raw API keys back in chat.

## Multi-Server Configuration Formats

Both formats below can be placed in process environment variables or `<skill_dir>/.env` (and can be combined; per-server env vars override matching fields from `ONEPANEL_SERVERS`):

1. **JSON list (`ONEPANEL_SERVERS` or `ONEPANEL_SERVERS=@./servers.json`)**:

```env
ONEPANEL_SERVERS='[{"name":"prod","url":"https://prod.example.com:9999","api_key":"...","policy":"strict"},{"name":"dev","url":"http://192.168.1.20:9999","api_key":"...","policy":"unrestricted"}]'
ONEPANEL_DEFAULT_SERVER=prod
```

2. **Named per-server variables (`ONEPANEL_<SERVER_NAME>_*`, case-insensitive)**:

```env
ONEPANEL_PROD_URL=https://prod.example.com:9999
ONEPANEL_PROD_API_KEY=...
ONEPANEL_PROD_POLICY=strict
```

3. **Global L0 allowlists and protected directory**:

- `ONEPANEL_INSTALL_DIR`: Protected 1Panel install dir(s), default `/opt/1panel`.
- `ONEPANEL_L0_SCRIPTS`: Multiple scripts promoted to L0 (JSON array, comma list, `@file.json`, or `ONEPANEL_L0_SCRIPT_1`, `_2`...).
- `ONEPANEL_L0_COMMANDS`: Multiple complex/multiline commands promoted to L0 via exact normalized match (JSON array with `
`, multiline double-quoted `.env` values, `base64:<...>`, `@file.json`, or indexed `ONEPANEL_L0_COMMAND_1`, `_2`...).

If multiple servers are configured and `ONEPANEL_DEFAULT_SERVER` is unset, always pass `--server <name>` (the client refuses to guess when target server is ambiguous).

## Three-Tier Permission Model and Read/Write Split

- **L0 (Read-Only and Promoted Allowlist) -> `scripts/onepanel_read.py`**: Safe to auto-approve in Agent runtimes. Permits only read-only APIs and exact matches in `ONEPANEL_L0_SCRIPTS` / `ONEPANEL_L0_COMMANDS`. Hard-blocks L1 and L2 (exit code `3`).
- **L1 (Standard Mutation) -> `scripts/onepanel_write.py --server <name> ... --approve`**: Regular state changes (start/stop/restart containers, create/update websites, edit files outside `ONEPANEL_INSTALL_DIR`).
- **L2 (High-Risk and Protected Files) -> `scripts/onepanel_write.py --server <name> ... --approve-l2`**: Destructive endpoints (`DELETE`, `/del`, `/prune`, `/clean`, `/uninstall`, `/restore`, `/reboot`), security-critical config (Firewall, SSH, Fail2ban, core auth/password/MFA/API settings), AND **any file modification or deletion inside `ONEPANEL_INSTALL_DIR` (default `/opt/1panel`)**. Never downgraded to L0.

## Core CLI Commands

```bash
# 1. List all configured servers and their policies
python3 scripts/onepanel_read.py servers

# 2. Check a specific server's active config and L0 allowlists
python3 scripts/onepanel_read.py --server prod config-check

# 3. Search endpoints and inspect full schema
python3 scripts/onepanel_read.py search "website ssl"
python3 scripts/onepanel_read.py describe POST /files/save

# 4. Evaluate exact tier for a request on a specific server
python3 scripts/onepanel_read.py --server prod policy-check POST /files/save   --data '{"path":"/opt/1panel/conf/app.yaml","content":"..."}'

# 5. Execute L0 read-only calls on a target server
python3 scripts/onepanel_read.py --server prod call GET /dashboard/base/os
python3 scripts/onepanel_read.py --server prod call POST /websites/search --data '{"page":1,"pageSize":20}'

# 6. Preview then execute L1 / L2 mutations via onepanel_write.py
python3 scripts/onepanel_write.py --server prod call POST /containers/operate   --data '{"names":["nginx"],"operation":"restart"}' --dry-run
python3 scripts/onepanel_write.py --server prod call POST /containers/operate   --data '{"names":["nginx"],"operation":"restart"}' --approve
python3 scripts/onepanel_write.py --server prod call POST /files/del   --data '{"path":"/opt/1panel/tmp/test.log","forceDelete":false}' --approve-l2
```

## Authentication Mechanism

Authenticated requests automatically attach `1Panel-Timestamp` (Unix seconds) and `1Panel-Token` (`md5("1panel" + api_key + timestamp)`). On `401`, verify the key in 1Panel (`Settings -> API Interface`), IP whitelist, and NTP clock sync.

## Domain Reference Catalog

Load only the domain reference file relevant to the current request (see `references/module-groups.md`):

- `references/module-groups.md`: Overview of all 9 domains, 52 tags, and 614 endpoints.
- `references/01-dashboard-monitor-host.md`: Dashboard, Monitor, Host, Host tool, Process, Disk Management, Device, TaskLog (46 endpoints).
- `references/02-containers-docker.md`: Container, Docker, Images, Image-repo, Compose, Compose-template, Network, Volume (68 endpoints).
- `references/03-websites-ssl-openresty.md`: Website, SSL, CA, Nginx, Acme, DNS, Domain, HTTPS, PHP, OpenResty (104 endpoints).
- `references/04-apps-runtimes.md`: App Store, Installed Apps, Runtimes, PHP Extensions (60 endpoints).
- `references/05-databases.md`: MySQL, PostgreSQL, Redis, Database Common (42 endpoints).
- `references/06-files-backups-cronjobs.md`: Files, Backup Accounts, Cronjobs, ScriptLibrary, Command, FTP (102 endpoints).
- `references/07-ai-agents-mcp.md`: AI, Ollama, GPU, Agents, MCP Servers (73 endpoints).
- `references/08-security-ssh-firewall.md`: Firewall, SSH, Fail2ban, ClamAV (46 endpoints).
- `references/09-system-settings-auth-logs.md`: System Setting, Auth, System Group, Logs, Menu Setting, Untagged (73 endpoints).
- `references/openapi_docs.json`: Complete bundled 1Panel v2.0 Swagger specification used by `search` and `describe`.
