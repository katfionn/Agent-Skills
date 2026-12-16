# Websites, OpenResty, SSL, ACME, DNS & Domains

网站管理、OpenResty/Nginx、HTTPS、SSL 证书、ACME、DNS、CA 与 PHP 站点配置 (Total endpoints: 104).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## Website (56)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/runtimes/del` | Delete runtime | `request*` (body:request.RuntimeDelete) |
| `GET` | `/runtimes/installed/delete/check/:id` | Delete runtime | - |
| `POST` | `/websites` | Create website | `request*` (body:request.WebsiteCreate) |
| `GET` | `/websites/:id` | Search website by id | `id*` (path:integer) |
| `POST` | `/websites/auths` | Get AuthBasic conf | `request*` (body:request.NginxAuthReq) |
| `POST` | `/websites/auths/path` | Get AuthBasic conf | `request*` (body:request.NginxAuthReq) |
| `POST` | `/websites/auths/path/update` | Get AuthBasic conf | `request*` (body:request.NginxPathAuthUpdate) |
| `POST` | `/websites/auths/update` | Get AuthBasic conf | `request*` (body:request.NginxAuthUpdate) |
| `POST` | `/websites/batch/group` | Batch set website group | `request*` (body:request.BatchWebsiteGroup) |
| `POST` | `/websites/batch/https` | Batch set HTTPS for websites | `request*` (body:request.BatchWebsiteHttps) |
| `POST` | `/websites/batch/operate` | Batch operate websites | `request*` (body:request.BatchWebsiteOp) |
| `POST` | `/websites/check` | Check before create website | `request*` (body:request.WebsiteInstallCheckReq) |
| `POST` | `/websites/cors/update` | Update CORS Config | `request*` (body:request.CorsConfigReq) |
| `GET` | `/websites/cors/{id}` | Get CORS Config | `id*` (path:integer) |
| `POST` | `/websites/crosssite` | Operate Cross Site Access | `request*` (body:request.CrossSiteAccessOp) |
| `GET` | `/websites/databases` | Get databases | - |
| `POST` | `/websites/databases` | Change website database | `request*` (body:request.ChangeDatabase) |
| `GET` | `/websites/default/html/:type` | Get default html | - |
| `POST` | `/websites/default/html/update` | Update default html | `request*` (body:request.WebsiteHtmlUpdate) |
| `POST` | `/websites/default/server` | Change default server | `request*` (body:request.WebsiteDefaultUpdate) |
| `POST` | `/websites/del` | Delete website | `request*` (body:request.WebsiteDelete) |
| `POST` | `/websites/dir` | Get website dir | `request*` (body:request.WebsiteCommonReq) |
| `POST` | `/websites/dir/permission` | Update Site Dir permission | `request*` (body:request.WebsiteUpdateDirPermission) |
| `POST` | `/websites/dir/update` | Update Site Dir | `request*` (body:request.WebsiteUpdateDir) |
| `POST` | `/websites/exec/composer` | Exec Composer | `request*` (body:request.ExecComposerReq) |
| `GET` | `/websites/lbs` | Get website upstreams | `request*` (body:request.WebsiteCommonReq) |
| `POST` | `/websites/lbs/create` | Create website upstream | `request*` (body:request.WebsiteLBCreate) |
| `POST` | `/websites/lbs/del` | Delete website upstream | `request*` (body:request.WebsiteLBDelete) |
| `POST` | `/websites/lbs/file` | Update website upstream file | `request*` (body:request.WebsiteLBUpdateFile) |
| `POST` | `/websites/lbs/update` | Update website upstream | `request*` (body:request.WebsiteLBUpdate) |
| `POST` | `/websites/leech` | Get AntiLeech conf | `request*` (body:request.NginxCommonReq) |
| `POST` | `/websites/leech/update` | Update AntiLeech | `request*` (body:request.NginxAntiLeechUpdate) |
| `GET` | `/websites/list` | List websites | - |
| `POST` | `/websites/log` | Operate website log | `request*` (body:request.WebsiteLogReq) |
| `POST` | `/websites/operate` | Operate website | `request*` (body:request.WebsiteOp) |
| `POST` | `/websites/options` | List website names | - |
| `POST` | `/websites/proxies` | Get proxy conf | `request*` (body:request.WebsiteProxyReq) |
| `POST` | `/websites/proxies/delete` | Delete proxy config | `request*` (body:request.WebsiteProxyDel) |
| `POST` | `/websites/proxies/file` | Update proxy file | `request*` (body:request.NginxProxyUpdate) |
| `POST` | `/websites/proxies/status` | Update proxy config status | `request*` (body:request.WebsiteProxyStatusUpdate) |
| `POST` | `/websites/proxies/update` | Update proxy conf | `request*` (body:request.WebsiteProxyConfig) |
| `POST` | `/websites/proxy/clear` | Clear Website proxy cache | - |
| `POST` | `/websites/proxy/config` | update website proxy cache config | `request*` (body:request.NginxProxyCacheUpdate) |
| `POST` | `/websites/realip/config` | Set Real IP | `request*` (body:request.WebsiteRealIP) |
| `GET` | `/websites/realip/config/{id}` | Get Real IP Config | `id*` (path:integer) |
| `POST` | `/websites/redirect` | Get redirect conf | `request*` (body:request.WebsiteProxyReq) |
| `POST` | `/websites/redirect/file` | Update redirect file | `request*` (body:request.NginxRedirectUpdate) |
| `POST` | `/websites/redirect/update` | Update redirect conf | `request*` (body:request.NginxRedirectReq) |
| `GET` | `/websites/resource/{id}` | Get website resource | `id*` (path:integer) |
| `POST` | `/websites/rewrite` | Get rewrite conf | `request*` (body:request.NginxRewriteReq) |
| `GET` | `/websites/rewrite/custom` | List custom rewrite | - |
| `POST` | `/websites/rewrite/custom` | Operate custom rewrite | `request*` (body:request.CustomRewriteOperate) |
| `POST` | `/websites/rewrite/update` | Update rewrite conf | `request*` (body:request.NginxRewriteUpdate) |
| `POST` | `/websites/search` | Page websites | `request*` (body:request.WebsiteSearch) |
| `POST` | `/websites/stream/update` | Update Stream Config | `request*` (body:request.StreamUpdate) |
| `POST` | `/websites/update` | Update website | `request*` (body:request.WebsiteUpdate) |

## Website SSL (12)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/ssl` | Create website ssl | `request*` (body:request.WebsiteSSLCreate) |
| `GET` | `/websites/ssl/:id` | Search website ssl by id | `id*` (path:integer) |
| `POST` | `/websites/ssl/del` | Delete website ssl | `request*` (body:request.WebsiteBatchDelReq) |
| `POST` | `/websites/ssl/download` | Download SSL  file | `request*` (body:request.WebsiteResourceReq) |
| `POST` | `/websites/ssl/list` | List website ssl | `request*` (body:request.WebsiteSSLListReq) |
| `POST` | `/websites/ssl/obtain` | Apply  ssl | `request*` (body:request.WebsiteSSLApply) |
| `POST` | `/websites/ssl/resolve` | Resolve website ssl | `request*` (body:request.WebsiteDNSReq) |
| `POST` | `/websites/ssl/search` | Page website ssl | `request*` (body:request.WebsiteSSLSearch) |
| `POST` | `/websites/ssl/update` | Update ssl | `request*` (body:request.WebsiteSSLUpdate) |
| `POST` | `/websites/ssl/upload` | Upload ssl | `request*` (body:request.WebsiteSSLUpload) |
| `POST` | `/websites/ssl/upload/file` | Upload SSL file | `type*` (formData:string), `description` (formData:string), `sslID` (formData:string), `privateKeyFile*` (formData:file), `certificateFile*` (formData:file) |
| `GET` | `/websites/ssl/website/:websiteId` | Search website ssl by website id | `websiteId*` (path:integer) |

## Website CA (7)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/ca` | Create website ca | `request*` (body:request.WebsiteCACreate) |
| `POST` | `/websites/ca/del` | Delete website ca | `request*` (body:request.WebsiteCommonReq) |
| `POST` | `/websites/ca/download` | Download CA file | `request*` (body:request.WebsiteResourceReq) |
| `POST` | `/websites/ca/obtain` | Obtain SSL | `request*` (body:request.WebsiteCAObtain) |
| `POST` | `/websites/ca/renew` | Obtain SSL | `request*` (body:request.WebsiteCAObtain) |
| `POST` | `/websites/ca/search` | Page website ca | `request*` (body:request.WebsiteCASearch) |
| `GET` | `/websites/ca/{id}` | Get website ca | `id*` (path:integer) |

## Website Nginx (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/websites/:id/config/:type` | Search website nginx by id | `id*` (path:integer) |
| `POST` | `/websites/config` | Load nginx conf | `request*` (body:request.NginxScopeReq) |
| `POST` | `/websites/config/update` | Update nginx conf | `request*` (body:request.NginxConfigUpdate) |
| `POST` | `/websites/nginx/update` | Update website nginx conf | `request*` (body:request.WebsiteNginxUpdate) |

## Website Acme (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/acme` | Create website acme account | `request*` (body:request.WebsiteAcmeAccountCreate) |
| `POST` | `/websites/acme/del` | Delete website acme account | `request*` (body:request.WebsiteResourceReq) |
| `POST` | `/websites/acme/search` | Page website acme accounts | `request*` (body:dto.PageInfo) |
| `POST` | `/websites/acme/update` | Update website acme account | `request*` (body:request.WebsiteAcmeAccountUpdate) |

## Website DNS (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/dns` | Create website dns account | `request*` (body:request.WebsiteDnsAccountCreate) |
| `POST` | `/websites/dns/del` | Delete website dns account | `request*` (body:request.WebsiteResourceReq) |
| `POST` | `/websites/dns/search` | Page website dns accounts | `request*` (body:dto.PageInfo) |
| `POST` | `/websites/dns/update` | Update website dns account | `request*` (body:request.WebsiteDnsAccountUpdate) |

## Website Domain (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/domains` | Create website domain | `request*` (body:request.WebsiteDomainCreate) |
| `GET` | `/websites/domains/:websiteId` | Search website domains by websiteId | `websiteId*` (path:integer) |
| `POST` | `/websites/domains/del` | Delete website domain | `request*` (body:request.WebsiteDomainDelete) |
| `POST` | `/websites/domains/update` | Update website domain | `request*` (body:request.WebsiteDomainUpdate) |

## Website HTTPS (2)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/websites/:id/https` | Load https conf | `id*` (path:integer) |
| `POST` | `/websites/:id/https` | Update https conf | `request*` (body:request.WebsiteHTTPSOp) |

## Website PHP (1)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/websites/php/version` | Update php version | `request*` (body:request.WebsitePHPVersionReq) |

## OpenResty (10)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/openresty` | Load OpenResty conf | - |
| `POST` | `/openresty/build` | Build OpenResty | `request*` (body:request.NginxBuildReq) |
| `POST` | `/openresty/file` | Update OpenResty conf by upload file | `request*` (body:request.NginxConfigFileUpdate) |
| `GET` | `/openresty/https` | Get default HTTPs status | - |
| `POST` | `/openresty/https` | Operate default HTTPs | `request*` (body:request.NginxDefaultHTTPSUpdate) |
| `GET` | `/openresty/modules` | Get OpenResty modules | - |
| `POST` | `/openresty/modules/update` | Update OpenResty module | `request*` (body:request.NginxModuleUpdate) |
| `POST` | `/openresty/scope` | Load partial OpenResty conf | `request*` (body:request.NginxScopeReq) |
| `GET` | `/openresty/status` | Load OpenResty status info | - |
| `POST` | `/openresty/update` | Update OpenResty conf | `request*` (body:request.NginxConfigUpdate) |
