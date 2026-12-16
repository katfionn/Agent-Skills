# Databases (MySQL, PostgreSQL, Redis & Common)

MySQL、PostgreSQL、Redis 及通用数据库管理与备份恢复 (Total endpoints: 42).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## Database (9)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/databases/db` | Create database | `request*` (body:dto.DatabaseCreate) |
| `GET` | `/databases/db/:name` | Get databases | - |
| `POST` | `/databases/db/check` | Check database | `request*` (body:dto.DatabaseCreate) |
| `POST` | `/databases/db/del` | Delete database | `request*` (body:dto.DatabaseDelete) |
| `POST` | `/databases/db/del/check` | Check before delete remote database | `request*` (body:dto.OperateByID) |
| `GET` | `/databases/db/item/:type` | List databases | - |
| `GET` | `/databases/db/list/:type` | List databases | - |
| `POST` | `/databases/db/search` | Page databases | `request*` (body:dto.DatabaseSearch) |
| `POST` | `/databases/db/update` | Update database | `request*` (body:dto.DatabaseUpdate) |

## Database Mysql (14)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/databases` | Create mysql database | `request*` (body:dto.MysqlDBCreate) |
| `POST` | `/databases/bind` | Bind user of mysql database | `request*` (body:dto.BindUser) |
| `POST` | `/databases/change/access` | Change mysql access | `request*` (body:dto.ChangeDBInfo) |
| `POST` | `/databases/change/password` | Change mysql password | `request*` (body:dto.ChangeDBInfo) |
| `POST` | `/databases/del` | Delete mysql database | `request*` (body:dto.MysqlDBDelete) |
| `POST` | `/databases/del/check` | Check before delete mysql database | `request*` (body:dto.MysqlDBDeleteCheck) |
| `POST` | `/databases/description/update` | Update mysql database description | `request*` (body:dto.UpdateDescription) |
| `POST` | `/databases/format/options` | List mysql database format collation options | `request*` (body:dto.OperationWithName) |
| `POST` | `/databases/load` | Load mysql database from remote | `request*` (body:dto.MysqlLoadDB) |
| `POST` | `/databases/remote` | Load mysql remote access | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/databases/search` | Page mysql databases | `request*` (body:dto.MysqlDBSearch) |
| `POST` | `/databases/status` | Load mysql status info | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/databases/variables` | Load mysql variables info | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/databases/variables/update` | Update mysql variables | `request*` (body:dto.MysqlVariablesUpdate) |

## Database PostgreSQL (9)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/databases/pg` | Create postgresql database | `request*` (body:dto.PostgresqlDBCreate) |
| `POST` | `/databases/pg/:database/load` | Load postgresql database from remote | `request*` (body:dto.PostgresqlLoadDB) |
| `POST` | `/databases/pg/bind` | Bind postgresql user | `request*` (body:dto.PostgresqlBindUser) |
| `POST` | `/databases/pg/del` | Delete postgresql database | `request*` (body:dto.PostgresqlDBDelete) |
| `POST` | `/databases/pg/del/check` | Check before delete postgresql database | `request*` (body:dto.PostgresqlDBDeleteCheck) |
| `POST` | `/databases/pg/description` | Update postgresql database description | `request*` (body:dto.UpdateDescription) |
| `POST` | `/databases/pg/password` | Change postgresql password | `request*` (body:dto.ChangeDBInfo) |
| `POST` | `/databases/pg/privileges` | Change postgresql privileges | `request*` (body:dto.ChangeDBInfo) |
| `POST` | `/databases/pg/search` | Page postgresql databases | `request*` (body:dto.PostgresqlDBSearch) |

## Database Redis (7)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/databases/redis/conf` | Load redis conf | `request*` (body:dto.LoadRedisStatus) |
| `POST` | `/databases/redis/conf/update` | Update redis conf | `request*` (body:dto.RedisConfUpdate) |
| `POST` | `/databases/redis/install/cli` | Install redis-cli | - |
| `POST` | `/databases/redis/password` | Change redis password | `request*` (body:dto.ChangeRedisPass) |
| `POST` | `/databases/redis/persistence/conf` | Load redis persistence conf | `request*` (body:dto.LoadRedisStatus) |
| `POST` | `/databases/redis/persistence/update` | Update redis persistence conf | `request*` (body:dto.RedisConfPersistenceUpdate) |
| `POST` | `/databases/redis/status` | Load redis status info | `request*` (body:dto.LoadRedisStatus) |

## Database Common (3)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/databases/common/info` | Load base info | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/databases/common/load/file` | Load Database conf | `request*` (body:dto.OperationWithNameAndType) |
| `POST` | `/databases/common/update/conf` | Update conf by upload file | `request*` (body:dto.DBConfUpdateByFile) |
