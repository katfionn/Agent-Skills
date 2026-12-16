# 1Panel v2 API Module Groups

Complete index of all **614 operations** across **52 tags** from 1Panel v2.0 OpenAPI (`basePath: /api/v2`).

| Reference File | Domain | Scope | Included Tags | Endpoints |
| :--- | :--- | :--- | :--- | ---: |
| `01-dashboard-monitor-host.md` | Dashboard, Monitoring, Host & Processes | 节点概览、系统监控、进程管理、磁盘与主机工具 | Dashboard, Monitor, Host, Host tool, Process, Disk Management, Device, TaskLog | 46 |
| `02-containers-docker.md` | Containers, Docker, Compose, Images & Networks | Docker 容器、镜像、镜像仓库、Compose 编排、网络与数据卷 | Container, Container Docker, Container Image, Container Image-repo, Container Compose, Container Compose-template, Container Network, Container Volume | 68 |
| `03-websites-ssl-openresty.md` | Websites, OpenResty, SSL, ACME, DNS & Domains | 网站管理、OpenResty/Nginx、HTTPS、SSL 证书、ACME、DNS、CA 与 PHP 站点配置 | Website, Website SSL, Website CA, Website Nginx, Website Acme, Website DNS, Website Domain, Website HTTPS, Website PHP, OpenResty | 104 |
| `04-apps-runtimes.md` | App Store, Runtimes & PHP Extensions | 应用商店、已安装应用、运行环境（PHP/Node/Java/Go/Python）与 PHP 扩展 | App, Runtime, PHP Extensions | 60 |
| `05-databases.md` | Databases (MySQL, PostgreSQL, Redis & Common) | MySQL、PostgreSQL、Redis 及通用数据库管理与备份恢复 | Database, Database Mysql, Database PostgreSQL, Database Redis, Database Common | 42 |
| `06-files-backups-cronjobs.md` | Files, Backup Accounts, Cronjobs, Scripts & FTP | 文件管理、备份账号、计划任务、脚本库、快捷命令与 FTP | File, Backup Account, Cronjob, ScriptLibrary, Command, FTP | 102 |
| `07-ai-agents-mcp.md` | AI Models, Ollama, GPU & MCP Servers | AI 大模型、Ollama、Agent、MCP Server 管理与配置 | AI, McpServer | 73 |
| `08-security-ssh-firewall.md` | Security: Firewall, SSH, Fail2ban & ClamAV | 防火墙规则、SSH 安全配置、Fail2ban 防护与 ClamAV 病毒查杀 | Firewall, SSH, Fail2ban, Clam | 46 |
| `09-system-settings-auth-logs.md` | System Settings, Auth, Groups, Menus & Logs | 系统设置、认证登录、分组管理、菜单设置、操作与系统日志及其他接口 | System Setting, Auth, System Group, Logs, Menu Setting, Untagged | 73 |

## Quick Lookup

- List configured servers: `python3 scripts/onepanel_read.py servers`
- Search any endpoint: `python3 scripts/onepanel_read.py search <keyword>`
- Filter by permission tier: `python3 scripts/onepanel_read.py search --tier L2`
- Inspect full schema: `python3 scripts/onepanel_read.py describe POST /websites/search`
