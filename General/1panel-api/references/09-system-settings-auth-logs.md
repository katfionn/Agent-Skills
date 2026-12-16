# System Settings, Auth, Groups, Menus & Logs

系统设置、认证登录、分组管理、菜单设置、操作与系统日志及其他接口 (Total endpoints: 73).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## System Setting (49)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/settings/api/config/generate/key` | generate api key | - |
| `POST` | `/core/settings/api/config/update` | Update api config | `request*` (body:dto.ApiInterfaceConfig) |
| `POST` | `/core/settings/bind/update` | Update system bind info | `request*` (body:dto.BindInfo) |
| `POST` | `/core/settings/by` | Load system setting by key | - |
| `POST` | `/core/settings/expired/handle` | Reset system password expired | `request*` (body:dto.PasswordUpdate) |
| `GET` | `/core/settings/interface` | Load system address | - |
| `GET` | `/core/settings/memo` | Load dashboard memo | - |
| `POST` | `/core/settings/memo` | Update dashboard memo | `request*` (body:dto.MemoUpdate) |
| `POST` | `/core/settings/menu/update` | Update system setting | `request*` (body:dto.SettingUpdate) |
| `POST` | `/core/settings/mfa` | Load mfa info | `request*` (body:dto.MfaCredential) |
| `POST` | `/core/settings/mfa/bind` | Bind mfa | `request*` (body:dto.MfaCredential) |
| `GET` | `/core/settings/passkey/list` | List passkeys | - |
| `POST` | `/core/settings/passkey/register/begin` | Begin passkey registration | `request*` (body:dto.PasskeyRegisterRequest) |
| `POST` | `/core/settings/passkey/register/finish` | Finish passkey registration | - |
| `DELETE` | `/core/settings/passkey/{id}` | Delete passkey | - |
| `POST` | `/core/settings/password/update` | Update system password | `request*` (body:dto.PasswordUpdate) |
| `POST` | `/core/settings/port/update` | Update system port | `request*` (body:dto.PortUpdate) |
| `POST` | `/core/settings/proxy/update` | Update proxy setting | `request*` (body:dto.ProxyUpdate) |
| `POST` | `/core/settings/search` | Load system setting info | - |
| `GET` | `/core/settings/search/available` | Load system available status | - |
| `POST` | `/core/settings/ssl/download` | Download system cert | - |
| `GET` | `/core/settings/ssl/info` | Load system cert info | - |
| `POST` | `/core/settings/ssl/update` | Update system ssl | `request*` (body:dto.SSLUpdate) |
| `POST` | `/core/settings/terminal/search` | Load system terminal setting info | - |
| `POST` | `/core/settings/terminal/update` | Update system terminal setting | `request*` (body:dto.TerminalInfo) |
| `POST` | `/core/settings/update` | Update system setting | `request*` (body:dto.SettingUpdate) |
| `GET` | `/core/settings/upgrade` | Load upgrade info | - |
| `POST` | `/core/settings/upgrade` | Upgrade | `request*` (body:dto.Upgrade) |
| `POST` | `/core/settings/upgrade/notes` | Load release notes by version | `request*` (body:dto.Upgrade) |
| `GET` | `/core/settings/upgrade/releases` | Load upgrade notes | - |
| `GET` | `/settings/basedir` | Load local backup dir | - |
| `POST` | `/settings/description/save` | Save common description | `request*` (body:dto.CommonDescription) |
| `GET` | `/settings/get/{key}` | Load system setting by key | `key*` (path:string) |
| `POST` | `/settings/search` | Load system setting info | - |
| `GET` | `/settings/search/available` | Load system available status | - |
| `POST` | `/settings/snapshot` | Create system snapshot | `request*` (body:dto.SnapshotCreate) |
| `POST` | `/settings/snapshot/del` | Delete system backup | `request*` (body:dto.SnapshotBatchDelete) |
| `POST` | `/settings/snapshot/description/update` | Update snapshot description | `request*` (body:dto.UpdateDescription) |
| `POST` | `/settings/snapshot/import` | Import system snapshot | `request*` (body:dto.SnapshotImport) |
| `GET` | `/settings/snapshot/load` | Load system snapshot data | - |
| `POST` | `/settings/snapshot/recover` | Recover system backup | `request*` (body:dto.SnapshotRecover) |
| `POST` | `/settings/snapshot/recreate` | Recreate system snapshot | `request*` (body:dto.OperateByID) |
| `POST` | `/settings/snapshot/rollback` | Rollback system backup | `request*` (body:dto.SnapshotRecover) |
| `POST` | `/settings/snapshot/search` | Page system snapshot | `request*` (body:dto.PageSnapshot) |
| `POST` | `/settings/ssh` | Save local conn info | - |
| `POST` | `/settings/ssh/check/info` | Check local conn info | - |
| `GET` | `/settings/ssh/conn` | Load local conn | - |
| `POST` | `/settings/ssh/conn/default` | Update local is conn | `request*` (body:dto.SSHDefaultConn) |
| `POST` | `/settings/update` | Update system setting | `request*` (body:dto.SettingUpdate) |

## Auth (7)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/core/auth/captcha` | Load captcha | - |
| `POST` | `/core/auth/login` | User login | `EntranceCode*` (header:string), `request*` (body:dto.Login) |
| `POST` | `/core/auth/logout` | User logout | - |
| `POST` | `/core/auth/mfalogin` | User login with mfa | `request*` (body:dto.MFALogin) |
| `POST` | `/core/auth/passkey/begin` | User login with passkey | - |
| `POST` | `/core/auth/passkey/finish` | User login with passkey | - |
| `GET` | `/core/auth/setting` | Get Setting For Login | - |

## System Group (8)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/groups` | Create group | `request*` (body:dto.GroupCreate) |
| `POST` | `/core/groups/del` | Delete group | `request*` (body:dto.OperateByID) |
| `POST` | `/core/groups/search` | List groups | `request*` (body:dto.GroupSearch) |
| `POST` | `/core/groups/update` | Update group | `request*` (body:dto.GroupUpdate) |
| `POST` | `/groups` | Create group | `request*` (body:dto.GroupCreate) |
| `POST` | `/groups/del` | Delete group | `request*` (body:dto.OperateByID) |
| `POST` | `/groups/search` | List groups | `request*` (body:dto.GroupSearch) |
| `POST` | `/groups/update` | Update group | `request*` (body:dto.GroupUpdate) |

## Logs (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/logs/clean` | Clean operation logs | `request*` (body:dto.CleanLog) |
| `POST` | `/core/logs/login` | Page login logs | `request*` (body:dto.SearchLgLogWithPage) |
| `POST` | `/core/logs/operation` | Page operation logs | `request*` (body:dto.SearchOpLogWithPage) |
| `GET` | `/logs/system/files` | Load system log files | - |

## Menu Setting (1)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/settings/menu/default` | Default menu | - |

## Untagged (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/containers/item/stats` | Load container stats size | `request*` (body:dto.OperationWithName) |
| `GET` | `/containers/limit` | Load container limits | - |
| `GET` | `/containers/list/stats` | Load container stats | - |
| `GET` | `/websites/proxy/config/{id}` | Get website proxy cache config | `id*` (path:integer) |
