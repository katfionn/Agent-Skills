# Containers, Docker, Compose, Images & Networks

Docker 容器、镜像、镜像仓库、Compose 编排、网络与数据卷 (Total endpoints: 68).

Use `python3 scripts/onepanel_read.py describe <METHOD> <PATH>` to inspect the full expanded request/response schemas and default permission tier.

## Container (24)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/containers` | Create container | `request*` (body:dto.ContainerOperate) |
| `POST` | `/containers/clean/log` | Clean container log | `request*` (body:dto.OperationWithName) |
| `POST` | `/containers/commit` | Commit Container | `request*` (body:dto.ContainerCommit) |
| `POST` | `/containers/compose/clean/log` | Clean compose log | `request*` (body:dto.ComposeLogClean) |
| `POST` | `/containers/files/content` | Get container file content | `request*` (body:dto.ContainerFileReq) |
| `POST` | `/containers/files/del` | Delete container file | `request*` (body:dto.ContainerFileBatchDeleteReq) |
| `POST` | `/containers/files/download` | Download container file | `request*` (body:dto.ContainerFileReq) |
| `POST` | `/containers/files/search` | List container files | `request*` (body:dto.ContainerFileReq) |
| `POST` | `/containers/files/size` | Get container file size | `request*` (body:dto.ContainerFileReq) |
| `POST` | `/containers/files/upload` | Upload container file | `containerID*` (formData:string), `path*` (formData:string), `file*` (formData:file) |
| `POST` | `/containers/info` | Load container info | `request*` (body:dto.OperationWithName) |
| `POST` | `/containers/inspect` | Container inspect | `request*` (body:dto.InspectReq) |
| `POST` | `/containers/list` | List containers | - |
| `POST` | `/containers/list/byimage` | List containers by image | - |
| `POST` | `/containers/operate` | Operate Container | `request*` (body:dto.ContainerOperation) |
| `POST` | `/containers/prune` | Clean container | `request*` (body:dto.ContainerPrune) |
| `POST` | `/containers/rename` | Rename Container | `request*` (body:dto.ContainerRename) |
| `POST` | `/containers/search` | Page containers | `request*` (body:dto.PageContainer) |
| `GET` | `/containers/search/log` | Container logs | `container` (query:string), `since` (query:string), `follow` (query:string), `tail` (query:string), `timestamp` (query:string) |
| `GET` | `/containers/stats/:id` | Container stats | `id*` (path:string) |
| `GET` | `/containers/status` | Load containers status | - |
| `POST` | `/containers/update` | Update container | `request*` (body:dto.ContainerOperate) |
| `POST` | `/containers/upgrade` | Upgrade container | `request*` (body:dto.ContainerUpgrade) |
| `POST` | `/containers/users` | Load container users | `request*` (body:dto.OperationWithName) |

## Container Docker (8)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/daemonjson` | Load docker daemon.json | - |
| `GET` | `/containers/daemonjson/file` | Load docker daemon.json | - |
| `POST` | `/containers/daemonjson/update` | Update docker daemon.json | `request*` (body:dto.SettingUpdate) |
| `POST` | `/containers/daemonjson/update/byfile` | Update docker daemon.json by upload file | `request*` (body:dto.DaemonJsonUpdateByFile) |
| `POST` | `/containers/docker/operate` | Operate docker | `request*` (body:dto.DockerOperation) |
| `GET` | `/containers/docker/status` | Load docker status | - |
| `POST` | `/containers/ipv6option/update` | Update docker daemon.json ipv6 option | `request*` (body:dto.LogOption) |
| `POST` | `/containers/logoption/update` | Update docker daemon.json log option | `request*` (body:dto.LogOption) |

## Container Image (10)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/image` | load images options | - |
| `GET` | `/containers/image/all` | List all images | - |
| `POST` | `/containers/image/build` | Build image | `request*` (body:dto.ImageBuild) |
| `POST` | `/containers/image/load` | Load image | `request*` (body:dto.ImageLoad) |
| `POST` | `/containers/image/pull` | Pull image | `request*` (body:dto.ImagePull) |
| `POST` | `/containers/image/push` | Push image | `request*` (body:dto.ImagePush) |
| `POST` | `/containers/image/remove` | Delete image | `request*` (body:dto.BatchDelete) |
| `POST` | `/containers/image/save` | Save image | `request*` (body:dto.ImageSave) |
| `POST` | `/containers/image/search` | Page images | `request*` (body:dto.PageImage) |
| `POST` | `/containers/image/tag` | Tag image | `request*` (body:dto.ImageTag) |

## Container Image-repo (6)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/repo` | List image repos | - |
| `POST` | `/containers/repo` | Create image repo | `request*` (body:dto.ImageRepoDelete) |
| `POST` | `/containers/repo/del` | Delete image repo | `request*` (body:dto.OperateByID) |
| `POST` | `/containers/repo/search` | Page image repos | `request*` (body:dto.SearchWithPage) |
| `POST` | `/containers/repo/status` | Load repo status | `request*` (body:dto.OperateByID) |
| `POST` | `/containers/repo/update` | Update image repo | `request*` (body:dto.ImageRepoUpdate) |

## Container Compose (6)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `POST` | `/containers/compose` | Create compose | `request*` (body:dto.ComposeCreate) |
| `POST` | `/containers/compose/env` | Load compose environment variables | `request*` (body:dto.FilePath) |
| `POST` | `/containers/compose/operate` | Operate compose | `request*` (body:dto.ComposeOperation) |
| `POST` | `/containers/compose/search` | Page composes | `request*` (body:dto.SearchWithPage) |
| `POST` | `/containers/compose/test` | Test compose | `request*` (body:dto.ComposeCreate) |
| `POST` | `/containers/compose/update` | Update compose | `request*` (body:dto.ComposeUpdate) |

## Container Compose-template (6)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/template` | List compose templates | - |
| `POST` | `/containers/template` | Create compose template | `request*` (body:dto.ComposeTemplateCreate) |
| `POST` | `/containers/template/batch` | Bacth compose template | `request*` (body:dto.ComposeTemplateBatch) |
| `POST` | `/containers/template/del` | Delete compose template | `request*` (body:dto.BatchDelete) |
| `POST` | `/containers/template/search` | Page compose templates | `request*` (body:dto.SearchWithPage) |
| `POST` | `/containers/template/update` | Update compose template | `request*` (body:dto.ComposeTemplateUpdate) |

## Container Network (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/network` | List networks | - |
| `POST` | `/containers/network` | Create network | `request*` (body:dto.NetworkCreate) |
| `POST` | `/containers/network/del` | Delete network | `request*` (body:dto.BatchDelete) |
| `POST` | `/containers/network/search` | Page networks | `request*` (body:dto.SearchWithPage) |

## Container Volume (4)

| Method | Path | Summary | Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/containers/volume` | List volumes | - |
| `POST` | `/containers/volume` | Create volume | `request*` (body:dto.VolumeCreate) |
| `POST` | `/containers/volume/del` | Delete volume | `request*` (body:dto.BatchDelete) |
| `POST` | `/containers/volume/search` | Page volumes | `request*` (body:dto.SearchWithPage) |
