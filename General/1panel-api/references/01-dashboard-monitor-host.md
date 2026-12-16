# Dashboard, Monitoring, Host & Processes

节点概览、系统监控、进程管理、磁盘与主机工具 (Total endpoints: 46).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## Dashboard (12)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/dashboard/app/launcher` | Load app launcher | - |
| `POST` | `/dashboard/app/launcher/option` | Load app launcher options | `request*` (body:dto.SearchByFilter) |
| `POST` | `/dashboard/app/launcher/show` | Update app Launcher | `request*` (body:dto.SettingUpdate) |
| `GET` | `/dashboard/base/:ioOption/:netOption` | Load dashboard base info | `ioOption*` (path:string), `netOption*` (path:string) |
| `GET` | `/dashboard/base/os` | Load os info | - |
| `GET` | `/dashboard/current/:ioOption/:netOption` | Load dashboard current info | `ioOption*` (path:string), `netOption*` (path:string) |
| `GET` | `/dashboard/current/node` | Load dashboard current info for node | - |
| `GET` | `/dashboard/current/top/cpu` | Load top cpu processes | - |
| `GET` | `/dashboard/current/top/mem` | Load top memory processes | - |
| `POST` | `/dashboard/quick/change` | Update quick jump | `request*` (body:dto.ChangeQuicks) |
| `GET` | `/dashboard/quick/option` | Load quick jump options | - |
| `POST` | `/dashboard/system/restart/:operation` | System restart | `operation*` (path:string) |

## Monitor (5)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/hosts/monitor/clean` | Clean monitor data | - |
| `POST` | `/hosts/monitor/gpu/search` | Load monitor data | `request*` (body:dto.MonitorGPUSearch) |
| `POST` | `/hosts/monitor/search` | Load monitor data | `request*` (body:dto.MonitorSearch) |
| `GET` | `/hosts/monitor/setting` | Load monitor setting | - |
| `POST` | `/hosts/monitor/setting/update` | Update monitor setting | `request*` (body:dto.MonitorSettingUpdate) |

## Host (1)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/hosts/components/{name}` | Check if a system component exists | `name*` (path:string) |

## Host tool (7)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/hosts/tool` | Get tool status | `request*` (body:request.HostToolReq) |
| `POST` | `/hosts/tool/config` | Get tool config | `request*` (body:request.HostToolConfig) |
| `POST` | `/hosts/tool/init` | Create Host tool Config | `request*` (body:request.HostToolCreate) |
| `POST` | `/hosts/tool/operate` | Operate tool | `request*` (body:request.HostToolReq) |
| `GET` | `/hosts/tool/supervisor/process` | Get Supervisor process config | - |
| `POST` | `/hosts/tool/supervisor/process` | Create Supervisor process | `request*` (body:request.SupervisorProcessConfig) |
| `POST` | `/hosts/tool/supervisor/process/file` | Get Supervisor process config file | `request*` (body:request.SupervisorProcessFileReq) |

## Process (3)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/process/listening` | Get Listening Process | - |
| `POST` | `/process/stop` | Stop Process | `request*` (body:request.ProcessReq) |
| `GET` | `/process/{pid}` | Get Process Info By PID | `pid*` (path:integer) |

## Disk Management (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/hosts/disks` | Get complete disk information | - |
| `POST` | `/hosts/disks/mount` | Mount disk | `request*` (body:request.DiskMountRequest) |
| `POST` | `/hosts/disks/partition` | Partition disk | `request*` (body:request.DiskPartitionRequest) |
| `POST` | `/hosts/disks/unmount` | Unmount disk | `request*` (body:request.DiskUnmountRequest) |

## Device (12)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/toolbox/clean` | Clean system | `request*` (body:array) |
| `POST` | `/toolbox/device/base` | Load device base info | - |
| `POST` | `/toolbox/device/check/dns` | Check device DNS conf | `request*` (body:dto.SettingUpdate) |
| `POST` | `/toolbox/device/conf` | load conf | `request*` (body:dto.OperationWithName) |
| `POST` | `/toolbox/device/update/byconf` | Update device conf by file | `request*` (body:dto.UpdateByNameAndFile) |
| `POST` | `/toolbox/device/update/conf` | Update device | `request*` (body:dto.SettingUpdate) |
| `POST` | `/toolbox/device/update/host` | Update device hosts | - |
| `POST` | `/toolbox/device/update/passwd` | Update device passwd | `request*` (body:dto.ChangePasswd) |
| `POST` | `/toolbox/device/update/swap` | Update device swap | `request*` (body:dto.SwapHelper) |
| `GET` | `/toolbox/device/users` | Load user list | - |
| `GET` | `/toolbox/device/zone/options` | list time zone options | - |
| `POST` | `/toolbox/scan` | Scan system | - |

## TaskLog (2)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/logs/tasks/executing/count` | Get the number of executing tasks | - |
| `POST` | `/logs/tasks/search` | Page task logs | `request*` (body:dto.SearchTaskLogReq) |
