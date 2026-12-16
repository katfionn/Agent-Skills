# Security: Firewall, SSH, Fail2ban & ClamAV

防火墙规则、SSH 安全配置、Fail2ban 防护与 ClamAV 病毒查杀 (Total endpoints: 46).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## Firewall (15)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/hosts/firewall/base` | Load firewall base info | `request*` (body:dto.OperationWithName) |
| `POST` | `/hosts/firewall/batch` | Batch operate rule | `request*` (body:dto.BatchRuleOperate) |
| `POST` | `/hosts/firewall/filter/chain/status` | load chain status with name | `request*` (body:dto.OperationWithName) |
| `POST` | `/hosts/firewall/filter/operate` | Apply/Unload/Init iptables filter | `request*` (body:dto.IptablesOp) |
| `POST` | `/hosts/firewall/filter/rule/batch` | Batch operate iptables filter rules | `request*` (body:dto.IptablesBatchOperate) |
| `POST` | `/hosts/firewall/filter/rule/operate` | Operate iptables filter rule | `request*` (body:dto.IptablesRuleOp) |
| `POST` | `/hosts/firewall/filter/search` | search iptables filter rules | `request*` (body:dto.SearchPageWithType) |
| `POST` | `/hosts/firewall/forward` | Operate forward rule | `request*` (body:dto.ForwardRuleOperate) |
| `POST` | `/hosts/firewall/ip` | Operate Ip rule | `request*` (body:dto.AddrRuleOperate) |
| `POST` | `/hosts/firewall/operate` | Operate firewall | `request*` (body:dto.FirewallOperation) |
| `POST` | `/hosts/firewall/port` | Create group | `request*` (body:dto.PortRuleOperate) |
| `POST` | `/hosts/firewall/search` | Page firewall rules | `request*` (body:dto.RuleSearch) |
| `POST` | `/hosts/firewall/update/addr` | Update Ip rule | `request*` (body:dto.AddrRuleUpdate) |
| `POST` | `/hosts/firewall/update/description` | Update rule description | `request*` (body:dto.UpdateFirewallDescription) |
| `POST` | `/hosts/firewall/update/port` | Update port rule | `request*` (body:dto.PortRuleUpdate) |

## SSH (12)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/hosts/ssh/cert` | Generate host SSH secret | `request*` (body:dto.RootCertOperate) |
| `POST` | `/hosts/ssh/cert/delete` | Delete host SSH secret | `request*` (body:dto.ForceDelete) |
| `POST` | `/hosts/ssh/cert/search` | Load host SSH secret | `request*` (body:dto.SearchWithPage) |
| `POST` | `/hosts/ssh/cert/sync` | Sycn host SSH secret | - |
| `POST` | `/hosts/ssh/cert/update` | Update host SSH secret | `request*` (body:dto.RootCertOperate) |
| `POST` | `/hosts/ssh/file` | Load host SSH conf | `request*` (body:dto.OperationWithName) |
| `POST` | `/hosts/ssh/file/update` | Update host SSH setting by file | `request*` (body:dto.SSHConfUpdate) |
| `POST` | `/hosts/ssh/log` | Load host SSH logs | `request*` (body:dto.SearchSSHLog) |
| `POST` | `/hosts/ssh/log/export` | Export host SSH logs | `request*` (body:dto.SearchSSHLog) |
| `POST` | `/hosts/ssh/operate` | Operate SSH | `request*` (body:dto.Operate) |
| `POST` | `/hosts/ssh/search` | Load host SSH setting info | - |
| `POST` | `/hosts/ssh/update` | Update host SSH setting | `request*` (body:dto.SSHUpdate) |

## Fail2ban (7)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/toolbox/fail2ban/base` | Load fail2ban base info | - |
| `GET` | `/toolbox/fail2ban/load/conf` | Load fail2ban conf | - |
| `POST` | `/toolbox/fail2ban/operate` | Operate fail2ban | `request*` (body:dto.Operate) |
| `POST` | `/toolbox/fail2ban/operate/sshd` | Operate sshd of fail2ban | `request*` (body:dto.Fail2BanSet) |
| `POST` | `/toolbox/fail2ban/search` | Page fail2ban ip list | `request*` (body:dto.Fail2BanSearch) |
| `POST` | `/toolbox/fail2ban/update` | Update fail2ban conf | `request*` (body:dto.Fail2BanUpdate) |
| `POST` | `/toolbox/fail2ban/update/byconf` | Update fail2ban conf by file | `request*` (body:dto.UpdateByFile) |

## Clam (12)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/toolbox/clam` | Create clam | `request*` (body:dto.ClamCreate) |
| `POST` | `/toolbox/clam/base` | Load clam base info | - |
| `POST` | `/toolbox/clam/del` | Delete clam | `request*` (body:dto.ClamDelete) |
| `POST` | `/toolbox/clam/file/search` | Load clam file | `request*` (body:dto.ClamFileReq) |
| `POST` | `/toolbox/clam/file/update` | Update clam file | `request*` (body:dto.UpdateByNameAndFile) |
| `POST` | `/toolbox/clam/handle` | Handle clam scan | `request*` (body:dto.OperateByID) |
| `POST` | `/toolbox/clam/operate` | Operate Clam | `request*` (body:dto.Operate) |
| `POST` | `/toolbox/clam/record/clean` | Clean clam record | `request*` (body:dto.OperateByID) |
| `POST` | `/toolbox/clam/record/search` | Page clam record | `request*` (body:dto.ClamLogSearch) |
| `POST` | `/toolbox/clam/search` | Page clam | `request*` (body:dto.SearchClamWithPage) |
| `POST` | `/toolbox/clam/status/update` | Update clam status | `request*` (body:dto.ClamUpdateStatus) |
| `POST` | `/toolbox/clam/update` | Update clam | `request*` (body:dto.ClamUpdate) |
