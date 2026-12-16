# Files, Backup Accounts, Cronjobs, Scripts & FTP

文件管理、备份账号、计划任务、脚本库、快捷命令与 FTP (Total endpoints: 102).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## File (40)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/files` | Create file | `request*` (body:request.FileCreate) |
| `POST` | `/files/batch/check` | Batch check file exist | `request*` (body:request.FilePathsCheck) |
| `POST` | `/files/batch/del` | Batch delete file | `request*` (body:request.FileBatchDelete) |
| `POST` | `/files/batch/role` | Batch change file mode and owner | `request*` (body:request.FileRoleReq) |
| `POST` | `/files/check` | Check file exist | `request*` (body:request.FilePathCheck) |
| `POST` | `/files/chunkdownload` | Chunk Download file | `request*` (body:request.FileDownload) |
| `POST` | `/files/chunkupload` | ChunkUpload file | `file*` (formData:file) |
| `POST` | `/files/compress` | Compress file | `request*` (body:request.FileCompress) |
| `POST` | `/files/content` | Load file content | `request*` (body:request.FileContentReq) |
| `POST` | `/files/convert` | Convert file | `request*` (body:request.FileConvert) |
| `POST` | `/files/convert/log` | Convert file | `request*` (body:dto.PageInfo) |
| `POST` | `/files/decompress` | Decompress file | `request*` (body:request.FileDeCompress) |
| `POST` | `/files/del` | Delete file | `request*` (body:request.FileDelete) |
| `POST` | `/files/depth/size` | Multi file size | `request*` (body:request.DirSizeReq) |
| `GET` | `/files/download` | Download file | - |
| `POST` | `/files/favorite` | Create favorite | `request*` (body:request.FavoriteCreate) |
| `POST` | `/files/favorite/del` | Delete favorite | `request*` (body:request.FavoriteDelete) |
| `POST` | `/files/favorite/search` | List favorites | `request*` (body:dto.PageInfo) |
| `POST` | `/files/mode` | Change file mode | `request*` (body:request.FileCreate) |
| `POST` | `/files/mount` | system mount | - |
| `POST` | `/files/move` | Move file | `request*` (body:request.FileMove) |
| `POST` | `/files/owner` | Change file owner | `request*` (body:request.FileRoleUpdate) |
| `POST` | `/files/preview` | Preview file content | `request*` (body:request.FileContentReq) |
| `POST` | `/files/read` | Read file by Line | `request*` (body:request.FileReadByLineReq) |
| `POST` | `/files/recycle/clear` | Clear RecycleBin files | - |
| `POST` | `/files/recycle/reduce` | Reduce RecycleBin files | `request*` (body:request.RecycleBinReduce) |
| `POST` | `/files/recycle/search` | List RecycleBin files | `request*` (body:dto.PageInfo) |
| `GET` | `/files/recycle/status` | Get RecycleBin status | - |
| `POST` | `/files/remark` | Set file remark | `request*` (body:request.FileRemarkUpdate) |
| `POST` | `/files/remarks` | Batch get file remarks | `request*` (body:request.FileRemarkBatch) |
| `POST` | `/files/rename` | Change file name | `request*` (body:request.FileRename) |
| `POST` | `/files/save` | Update file content | `request*` (body:request.FileEdit) |
| `POST` | `/files/search` | List files | `request*` (body:request.FileOption) |
| `POST` | `/files/size` | Load file size | `request*` (body:request.DirSizeReq) |
| `POST` | `/files/tree` | Load files tree | `request*` (body:request.FileOption) |
| `POST` | `/files/upload` | Upload file | `file*` (formData:file) |
| `POST` | `/files/upload/search` | Page file | `request*` (body:request.SearchUploadWithPage) |
| `POST` | `/files/user/group` | system user and group | - |
| `POST` | `/files/wget` | Wget file | `request*` (body:request.FileWget) |
| `POST` | `/files/wget/stop` | Stop wget file download | `request*` (body:request.FileProcessReq) |

## Backup Account (25)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/backups` | Create backup account | `request*` (body:dto.BackupOperate) |
| `POST` | `/backups/backup` | Backup system data | `request*` (body:dto.CommonBackup) |
| `POST` | `/backups/buckets` | List buckets | `request*` (body:dto.ForBuckets) |
| `POST` | `/backups/check` | Check backup account | `request*` (body:dto.BackupOperate) |
| `POST` | `/backups/del` | Delete backup account | `request*` (body:dto.OperateByID) |
| `GET` | `/backups/local` | get local backup dir | - |
| `GET` | `/backups/options` | Load backup account options | - |
| `POST` | `/backups/record/del` | Delete backup record | `request*` (body:dto.BatchDeleteReq) |
| `POST` | `/backups/record/description/update` | Update backup record description | `request*` (body:dto.UpdateDescription) |
| `POST` | `/backups/record/download` | Download backup record | `request*` (body:dto.DownloadRecord) |
| `POST` | `/backups/record/search` | Page backup records | `request*` (body:dto.RecordSearch) |
| `POST` | `/backups/record/search/bycronjob` | Page backup records by cronjob | `request*` (body:dto.RecordSearchByCronjob) |
| `POST` | `/backups/record/size` | Load backup record size | `request*` (body:dto.SearchForSize) |
| `POST` | `/backups/recover` | Recover system data | `request*` (body:dto.CommonRecover) |
| `POST` | `/backups/recover/byupload` | Recover system data by upload | `request*` (body:dto.CommonRecover) |
| `POST` | `/backups/refresh/token` | Refresh token | `request*` (body:dto.BackupOperate) |
| `POST` | `/backups/search` | Search backup accounts with page | `request*` (body:dto.SearchPageWithType) |
| `POST` | `/backups/search/files` | List files from backup accounts | `request*` (body:dto.OperateByID) |
| `POST` | `/backups/update` | Update backup account | `request*` (body:dto.BackupOperate) |
| `POST` | `/backups/upload` | Upload file for recover | `request*` (body:dto.UploadForRecover) |
| `POST` | `/core/backups` | Create backup account | `request*` (body:dto.BackupOperate) |
| `GET` | `/core/backups/client/:clientType` | Load backup account base info | - |
| `POST` | `/core/backups/del` | Delete backup account | `request*` (body:dto.OperateByName) |
| `POST` | `/core/backups/refresh/token` | Refresh token | `request*` (body:dto.OperateByName) |
| `POST` | `/core/backups/update` | Update backup account | `request*` (body:dto.BackupOperate) |

## Cronjob (16)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/cronjobs` | Create cronjob | `request*` (body:dto.CronjobOperate) |
| `POST` | `/cronjobs/del` | Delete cronjob | `request*` (body:dto.CronjobBatchDelete) |
| `POST` | `/cronjobs/export` | Export cronjob list | `request*` (body:dto.OperateByIDs) |
| `POST` | `/cronjobs/group/update` | Update cronjob group | `request*` (body:dto.ChangeGroup) |
| `POST` | `/cronjobs/handle` | Handle cronjob once | `request*` (body:dto.OperateByID) |
| `POST` | `/cronjobs/import` | Import cronjob list | `request*` (body:dto.CronjobImport) |
| `POST` | `/cronjobs/load/info` | Load cronjob info | `request*` (body:dto.OperateByID) |
| `POST` | `/cronjobs/next` | Load cronjob spec time | `request*` (body:dto.CronjobSpec) |
| `POST` | `/cronjobs/records/clean` | Clean job records | `request*` (body:dto.CronjobClean) |
| `POST` | `/cronjobs/records/log` | Load Cronjob record log | `request*` (body:dto.OperateByID) |
| `GET` | `/cronjobs/script/options` | Load script options | - |
| `POST` | `/cronjobs/search` | Page cronjobs | `request*` (body:dto.PageCronjob) |
| `POST` | `/cronjobs/search/records` | Page job records | `request*` (body:dto.SearchRecord) |
| `POST` | `/cronjobs/status` | Update cronjob status | `request*` (body:dto.CronjobUpdateStatus) |
| `POST` | `/cronjobs/stop` | Handle stop job | `request*` (body:dto.OperateByID) |
| `POST` | `/cronjobs/update` | Update cronjob | `request*` (body:dto.CronjobOperate) |

## ScriptLibrary (5)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/script` | Add script | `request*` (body:dto.ScriptOperate) |
| `POST` | `/core/script/del` | Delete script | `request*` (body:dto.OperateByIDs) |
| `POST` | `/core/script/search` | Page script | `request*` (body:dto.SearchPageWithGroup) |
| `POST` | `/core/script/sync` | Sync script from remote | `request*` (body:dto.OperateByTaskID) |
| `POST` | `/core/script/update` | Update script | `request*` (body:dto.ScriptOperate) |

## Command (8)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/core/commands` | Create command | `request*` (body:dto.CommandOperate) |
| `GET` | `/core/commands/command` | List commands | `request*` (body:dto.OperateByType) |
| `POST` | `/core/commands/del` | Delete command | `request*` (body:dto.OperateByIDs) |
| `POST` | `/core/commands/export` | Export command | - |
| `POST` | `/core/commands/import` | Import command | - |
| `POST` | `/core/commands/search` | Page commands | `request*` (body:dto.SearchWithPage) |
| `GET` | `/core/commands/tree` | Tree commands | `request*` (body:dto.OperateByType) |
| `POST` | `/core/commands/update` | Update command | `request*` (body:dto.CommandOperate) |

## FTP (8)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/toolbox/ftp` | Create FTP user | `request*` (body:dto.FtpCreate) |
| `GET` | `/toolbox/ftp/base` | Load FTP base info | - |
| `POST` | `/toolbox/ftp/del` | Delete FTP user | `request*` (body:dto.BatchDeleteReq) |
| `POST` | `/toolbox/ftp/log/search` | Load FTP operation log | `request*` (body:dto.FtpLogSearch) |
| `POST` | `/toolbox/ftp/operate` | Operate FTP | `request*` (body:dto.Operate) |
| `POST` | `/toolbox/ftp/search` | Page FTP user | `request*` (body:dto.SearchWithPage) |
| `POST` | `/toolbox/ftp/sync` | Sync FTP user | `request*` (body:dto.BatchDeleteReq) |
| `POST` | `/toolbox/ftp/update` | Update FTP user | `request*` (body:dto.FtpUpdate) |
