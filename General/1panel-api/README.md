# 1Panel v2 Multi-Server API Skill (`1panel-api`)

通用标准 Agent Skill 包（零第三方依赖、纯 Python 3 标准库），适配 Claude Code、Codex、Cursor、Antigravity、Qoder、Trae、ChatGPT、Grok、Manus、OpenHands、FastGPT、Dot、Rakazo 等主流智能体。

覆盖 1Panel v2.0 OpenAPI 全部 **614 个接口（52 个标签）**，支持**多服务器 JSON 列表 / 命名环境变量配置**、**按节点独立权限策略（严格 / 只读 / 无限制）**、**三级权限分层与读写入口拆分**、**1Panel 安装目录文件修改/删除强制 L2 保护**，以及 **L0 脚本与复杂多行命令白名单**。

## 多服务器配置方式（环境变量优先，自动降级至 `.env`）

### 方式 1：JSON 列表（推荐，`ONEPANEL_SERVERS`）

每台服务器包含 `name`、`url`、`api_key`、`policy`（默认 `strict` 严格，还支持 `read-only` 只读、`unrestricted` 无限制）：

```env
ONEPANEL_SERVERS='[
  {"name": "prod", "url": "https://prod.example.com:9999", "api_key": "YOUR_KEY", "policy": "strict"},
  {"name": "staging", "url": "http://192.168.1.20:9999", "api_key": "YOUR_KEY", "policy": "read-only"},
  {"name": "dev", "url": "http://192.168.1.30:9999", "api_key": "YOUR_KEY", "policy": "unrestricted"}
]'
ONEPANEL_DEFAULT_SERVER=prod
```

也支持指向外部文件：`ONEPANEL_SERVERS=@./servers.json`。

### 方式 2：按服务器名设置环境变量（`ONEPANEL_<SERVER_NAME>_*`）

服务器名大小写不敏感，连字符 `-` 会自动匹配下划线 `_`，可直接独立使用，也可覆盖 JSON 列表中对应节点的单项字段：

```bash
export ONEPANEL_PROD_URL="https://prod.example.com:9999"
export ONEPANEL_PROD_API_KEY="YOUR_PROD_KEY"
export ONEPANEL_PROD_POLICY="strict"

export ONEPANEL_DEV_URL="http://192.168.1.30:9999"
export ONEPANEL_DEV_API_KEY="YOUR_DEV_KEY"
export ONEPANEL_DEV_POLICY="unrestricted"
```

## 权限策略与读写入口拆分

- **`strict`（默认 / 严格）**：L0 在 `onepanel_read.py` 自动执行；L1 需 `onepanel_write.py --approve`；L2 需 `onepanel_write.py --approve-l2`。
- **`read-only`（只读）**：仅允许 L0 操作，拦截全部 L1/L2 写操作。
- **`unrestricted`（无限制）**：在 `onepanel_write.py` 中直接放行 L1/L2（`onepanel_read.py` 仍仅放行 L0）。
- **1Panel 安装目录强制 L2 保护**：针对 `ONEPANEL_INSTALL_DIR`（默认 `/opt/1panel`）内文件的修改或删除强制判定为 L2，不可降级为 L0。
- **L0 脚本与复杂多行命令白名单**：通过 `ONEPANEL_L0_SCRIPTS` 与 `ONEPANEL_L0_COMMANDS`（支持 JSON 数组、`.env` 原生多行双引号、`ONEPANEL_L0_COMMAND_1/2` 编号、`base64:`、`@文件`）配置多个值，命令采用规范化精确匹配防注入。

## 常用命令

```bash
# 查看已配置的所有服务器及其权限策略
python3 scripts/onepanel_read.py servers

# 指定服务器执行只读查询
python3 scripts/onepanel_read.py --server prod call GET /dashboard/base/os

# 指定服务器执行写操作（strict 策略下需审批参数）
python3 scripts/onepanel_write.py --server prod call POST /containers/operate \
  --data '{"names":["nginx"],"operation":"restart"}' --approve
```
