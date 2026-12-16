# AI Models, Ollama, GPU & MCP Servers

AI 大模型、Ollama、Agent、MCP Server 管理与配置 (Total endpoints: 73).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## AI (65)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/ai/agents` | Create Agent | `request*` (body:dto.AgentCreateReq) |
| `POST` | `/ai/agents/accounts` | Create Agent account | `request*` (body:dto.AgentAccountCreateReq) |
| `POST` | `/ai/agents/accounts/delete` | Delete Agent account | `request*` (body:dto.AgentAccountDeleteReq) |
| `POST` | `/ai/agents/accounts/models` | List Agent account models | `request*` (body:dto.AgentAccountModelReq) |
| `POST` | `/ai/agents/accounts/models/create` | Create Agent account model | `request*` (body:dto.AgentAccountModelCreateReq) |
| `POST` | `/ai/agents/accounts/models/delete` | Delete Agent account model | `request*` (body:dto.AgentAccountModelDeleteReq) |
| `POST` | `/ai/agents/accounts/models/update` | Update Agent account model | `request*` (body:dto.AgentAccountModelUpdateReq) |
| `POST` | `/ai/agents/accounts/search` | Page Agent accounts | `request*` (body:dto.AgentAccountSearch) |
| `POST` | `/ai/agents/accounts/update` | Update Agent account | `request*` (body:dto.AgentAccountUpdateReq) |
| `POST` | `/ai/agents/accounts/verify` | Verify Agent account | `request*` (body:dto.AgentAccountVerifyReq) |
| `POST` | `/ai/agents/agent/bind` | Bind Agent role channel | `request*` (body:dto.AgentRoleBindReq) |
| `POST` | `/ai/agents/agent/channels` | Get Agent role channels from config file | `request*` (body:dto.AgentRoleChannelsReq) |
| `POST` | `/ai/agents/agent/create` | Create Agent role | `request*` (body:dto.AgentRoleCreateReq) |
| `POST` | `/ai/agents/agent/delete` | Delete Agent role | `request*` (body:dto.AgentRoleDeleteReq) |
| `POST` | `/ai/agents/agent/list` | Get configured Agent roles from config file | `request*` (body:dto.AgentConfiguredAgentsReq) |
| `POST` | `/ai/agents/agent/md/list` | Get Agent role markdown files | `request*` (body:dto.AgentRoleMarkdownFilesReq) |
| `POST` | `/ai/agents/agent/md/update` | Update Agent role markdown file | `request*` (body:dto.AgentRoleMarkdownFilesUpdateReq) |
| `POST` | `/ai/agents/agent/unbind` | Unbind Agent role channel | `request*` (body:dto.AgentRoleBindReq) |
| `POST` | `/ai/agents/channel/dingtalk/get` | Get Agent DingTalk channel config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/channel/dingtalk/update` | Update Agent DingTalk channel config | `request*` (body:dto.AgentDingTalkConfigUpdateReq) |
| `POST` | `/ai/agents/channel/discord/get` | Get Agent Discord channel config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/channel/discord/update` | Update Agent Discord channel config | `request*` (body:dto.AgentDiscordConfigUpdateReq) |
| `POST` | `/ai/agents/channel/feishu/get` | Get Agent Feishu channel config | `request*` (body:dto.AgentFeishuConfigReq) |
| `POST` | `/ai/agents/channel/feishu/update` | Update Agent Feishu channel config | `request*` (body:dto.AgentFeishuConfigUpdateReq) |
| `POST` | `/ai/agents/channel/pairing/approve` | Approve Agent channel pairing code | `request*` (body:dto.AgentChannelPairingApproveReq) |
| `POST` | `/ai/agents/channel/qqbot/get` | Get Agent QQ Bot channel config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/channel/qqbot/update` | Update Agent QQ Bot channel config | `request*` (body:dto.AgentQQBotConfigUpdateReq) |
| `POST` | `/ai/agents/channel/telegram/get` | Get Agent Telegram channel config | `request*` (body:dto.AgentTelegramConfigReq) |
| `POST` | `/ai/agents/channel/telegram/update` | Update Agent Telegram channel config | `request*` (body:dto.AgentTelegramConfigUpdateReq) |
| `POST` | `/ai/agents/channel/wecom/get` | Get Agent QQ Bot channel config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/channel/wecom/update` | Update Agent WeCom channel config | `request*` (body:dto.AgentWecomConfigUpdateReq) |
| `POST` | `/ai/agents/channel/weixin/login` | Login Agent Weixin channel | `request*` (body:dto.AgentWeixinLoginReq) |
| `POST` | `/ai/agents/config-file/get` | Get Agent config file | `request*` (body:dto.AgentConfigFileReq) |
| `POST` | `/ai/agents/config-file/update` | Update Agent config file | `request*` (body:dto.AgentConfigFileUpdateReq) |
| `POST` | `/ai/agents/delete` | Delete Agent | `request*` (body:dto.AgentDeleteReq) |
| `POST` | `/ai/agents/model/get` | Get Agent model config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/model/update` | Update Agent model config | `request*` (body:dto.AgentModelConfigUpdateReq) |
| `POST` | `/ai/agents/other/get` | Get Agent Other config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/other/update` | Update Agent Other config | `request*` (body:dto.AgentOtherConfigUpdateReq) |
| `POST` | `/ai/agents/overview` | Get Agent overview | `request*` (body:dto.AgentOverviewReq) |
| `POST` | `/ai/agents/plugin/check` | Check Agent plugin installation status | `request*` (body:dto.AgentPluginCheckReq) |
| `POST` | `/ai/agents/plugin/install` | Install Agent plugin | `request*` (body:dto.AgentPluginInstallReq) |
| `POST` | `/ai/agents/plugin/uninstall` | Uninstall Agent plugin | `request*` (body:dto.AgentPluginUninstallReq) |
| `POST` | `/ai/agents/plugin/upgrade` | Upgrade Agent plugin | `request*` (body:dto.AgentPluginUpgradeReq) |
| `GET` | `/ai/agents/providers` | Get Providers | - |
| `POST` | `/ai/agents/remark` | Update Agent remark | `request*` (body:dto.AgentRemarkUpdateReq) |
| `POST` | `/ai/agents/search` | Page Agents | `request*` (body:dto.SearchWithPage) |
| `POST` | `/ai/agents/security/get` | Get Agent Security config | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/security/update` | Update Agent Security config | `request*` (body:dto.AgentSecurityConfigUpdateReq) |
| `POST` | `/ai/agents/skills/install` | Install Agent skill | `request*` (body:dto.AgentSkillInstallReq) |
| `POST` | `/ai/agents/skills/list` | List Agent skills | `request*` (body:dto.AgentIDReq) |
| `POST` | `/ai/agents/skills/search` | Search Agent skills | `request*` (body:dto.AgentSkillSearchReq) |
| `POST` | `/ai/agents/skills/update` | Update Agent skill status | `request*` (body:dto.AgentSkillUpdateReq) |
| `POST` | `/ai/agents/token/reset` | Reset Agent token | `request*` (body:dto.AgentTokenResetReq) |
| `POST` | `/ai/agents/website/bind` | Bind Agent website | `request*` (body:dto.AgentWebsiteBindReq) |
| `POST` | `/ai/domain/bind` | Bind domain | `request*` (body:dto.OllamaBindDomain) |
| `POST` | `/ai/domain/get` | Get bind domain | `request*` (body:dto.OllamaBindDomainReq) |
| `GET` | `/ai/gpu/load` | Load gpu / xpu info | - |
| `POST` | `/ai/ollama/close` | Close Ollama model conn | `request*` (body:dto.OllamaModelName) |
| `POST` | `/ai/ollama/model` | Create Ollama model | `request*` (body:dto.OllamaModelName) |
| `POST` | `/ai/ollama/model/del` | Delete Ollama model | `request*` (body:dto.ForceDelete) |
| `POST` | `/ai/ollama/model/load` | Page Ollama models | `request*` (body:dto.OllamaModelName) |
| `POST` | `/ai/ollama/model/recreate` | Rereate Ollama model | `request*` (body:dto.OllamaModelName) |
| `POST` | `/ai/ollama/model/search` | Page Ollama models | `request*` (body:dto.SearchWithPage) |
| `POST` | `/ai/ollama/model/sync` | Sync Ollama model list | - |

## McpServer (8)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/ai/mcp/domain/bind` | Bind Domain for mcp server | `request*` (body:request.McpBindDomain) |
| `GET` | `/ai/mcp/domain/get` | Get bin Domain for mcp server | - |
| `POST` | `/ai/mcp/domain/update` | Update bind Domain for mcp server | `request*` (body:request.McpBindDomainUpdate) |
| `POST` | `/ai/mcp/search` | List mcp servers | `request*` (body:request.McpServerSearch) |
| `POST` | `/ai/mcp/server` | Create mcp server | `request*` (body:request.McpServerCreate) |
| `POST` | `/ai/mcp/server/del` | Delete mcp server | `request*` (body:request.McpServerDelete) |
| `POST` | `/ai/mcp/server/op` | Operate mcp server | `request*` (body:request.McpServerOperate) |
| `POST` | `/ai/mcp/server/update` | Update mcp server | `request*` (body:request.McpServerUpdate) |
