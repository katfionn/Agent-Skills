# App Store, Runtimes & PHP Extensions

应用商店、已安装应用、运行环境（PHP/Node/Java/Go/Python）与 PHP 扩展 (Total endpoints: 60).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## App (31)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/apps/:key` | Search app by key | `key*` (path:string) |
| `GET` | `/apps/checkupdate` | Get app list update | - |
| `GET` | `/apps/detail/:appId/:version/:type` | Search app detail by appid | `appId*` (path:integer), `version*` (path:string), `version*` (path:string) |
| `GET` | `/apps/detail/node/:appKey/:version` | Search app detail by appkey and version | `appId*` (path:integer), `version*` (path:string) |
| `GET` | `/apps/details/:id` | Get app detail by id | `appId*` (path:integer) |
| `GET` | `/apps/icon/:key` | Get app icon by app_id | `appId*` (path:integer) |
| `POST` | `/apps/ignored/cancel` | Cancel Ignore Upgrade App | `request*` (body:request.ReqWithID) |
| `GET` | `/apps/ignored/detail` | List Upgrade Ignored App | - |
| `POST` | `/apps/install` | Install app | `request*` (body:request.AppInstallCreate) |
| `POST` | `/apps/installed/check` | Check app installed | `request*` (body:request.AppInstalledInfo) |
| `POST` | `/apps/installed/conf` | Search default config by key | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/apps/installed/config/update` | Update app config | `request*` (body:request.AppConfigUpdate) |
| `POST` | `/apps/installed/conninfo` | Search app password by key | `request*` (body:dto.OperationWithNameAndType) |
| `GET` | `/apps/installed/delete/check/:appInstallId` | Check before delete | `appInstallId*` (path:integer) |
| `POST` | `/apps/installed/ignore` | Ignore Upgrade App | `request*` (body:request.AppIgnoreUpgradeReq) |
| `GET` | `/apps/installed/info/:appInstallId` | Get app install info | `appInstallId*` (path:integer) |
| `GET` | `/apps/installed/list` | List app installed | - |
| `POST` | `/apps/installed/loadport` | Search app port by key | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/apps/installed/op` | Operate installed app | `request*` (body:request.AppInstalledOperate) |
| `GET` | `/apps/installed/params/:appInstallId` | Search params by appInstallId | `appInstallId*` (path:string) |
| `POST` | `/apps/installed/params/update` | Change app params | `request*` (body:request.AppInstalledUpdate) |
| `POST` | `/apps/installed/port/change` | Change app port | `request*` (body:request.PortUpdate) |
| `POST` | `/apps/installed/search` | Page app installed | `request*` (body:request.AppInstalledSearch) |
| `POST` | `/apps/installed/sync` | Sync app installed | - |
| `POST` | `/apps/installed/update/versions` | Search app update version by install id | `appInstallId*` (path:integer) |
| `POST` | `/apps/search` | List apps | `request*` (body:request.AppSearch) |
| `GET` | `/apps/services/:key` | Search app service by key | `key*` (path:string) |
| `POST` | `/apps/sync/local` | Sync local  app list | - |
| `POST` | `/apps/sync/remote` | Sync remote app list | - |
| `GET` | `/core/settings/apps/store/config` | Get appstore config | - |
| `POST` | `/core/settings/apps/store/update` | Update appstore config | `request*` (body:dto.AppstoreUpdate) |

## Runtime (25)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/runtimes` | Create runtime | `request*` (body:request.RuntimeCreate) |
| `GET` | `/runtimes/:id` | Get runtime | `id*` (path:string) |
| `POST` | `/runtimes/node/modules` | Get Node modules | `request*` (body:request.NodeModuleReq) |
| `POST` | `/runtimes/node/modules/operate` | Operate Node modules | `request*` (body:request.NodeModuleReq) |
| `POST` | `/runtimes/node/package` | Get Node package scripts | `request*` (body:request.NodePackageReq) |
| `POST` | `/runtimes/operate` | Operate runtime | `request*` (body:request.RuntimeOperate) |
| `GET` | `/runtimes/php/:id/extensions` | Get php runtime extension | `id*` (path:string) |
| `POST` | `/runtimes/php/config` | Update runtime php conf | `request*` (body:request.PHPConfigUpdate) |
| `GET` | `/runtimes/php/config/:id` | Load php runtime conf | `id*` (path:integer) |
| `GET` | `/runtimes/php/container/:id` | Get PHP container config | `id*` (path:integer) |
| `POST` | `/runtimes/php/container/update` | Update PHP container config | `request*` (body:request.PHPContainerConfig) |
| `POST` | `/runtimes/php/extensions/install` | Install php extension | `request*` (body:request.PHPExtensionInstallReq) |
| `POST` | `/runtimes/php/extensions/uninstall` | UnInstall php extension | `request*` (body:request.PHPExtensionInstallReq) |
| `POST` | `/runtimes/php/file` | Get php conf file | `request*` (body:request.PHPFileReq) |
| `POST` | `/runtimes/php/fpm/config` | Update fpm config | `request*` (body:request.FPMConfig) |
| `GET` | `/runtimes/php/fpm/config/:id` | Get fpm config | `id*` (path:integer) |
| `GET` | `/runtimes/php/fpm/status/:id` | Get PHP runtime status | `id*` (path:integer) |
| `POST` | `/runtimes/php/update` | Update php conf file | `request*` (body:request.PHPFileUpdate) |
| `POST` | `/runtimes/remark` | Update runtime remark | `request*` (body:request.RuntimeRemark) |
| `POST` | `/runtimes/search` | List runtimes | `request*` (body:request.RuntimeSearch) |
| `POST` | `/runtimes/supervisor/process` | Operate supervisor process | `request*` (body:request.PHPSupervisorProcessConfig) |
| `GET` | `/runtimes/supervisor/process/:id` | Get supervisor process | `id*` (path:integer) |
| `POST` | `/runtimes/supervisor/process/file` | Operate supervisor process file | `request*` (body:request.PHPSupervisorProcessFileReq) |
| `POST` | `/runtimes/sync` | Sync runtime status | - |
| `POST` | `/runtimes/update` | Update runtime | `request*` (body:request.RuntimeUpdate) |

## PHP Extensions (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/runtimes/php/extensions` | Create Extensions | `request*` (body:request.PHPExtensionsCreate) |
| `POST` | `/runtimes/php/extensions/del` | Delete Extensions | `request*` (body:request.PHPExtensionsDelete) |
| `POST` | `/runtimes/php/extensions/search` | Page Extensions | `request*` (body:request.PHPExtensionsSearch) |
| `POST` | `/runtimes/php/extensions/update` | Update Extensions | `request*` (body:request.PHPExtensionsUpdate) |
