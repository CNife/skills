# Alternates 与配置存储路由

## Alternates 细则

- **模板与覆盖**：若目标由模板生成，从 `yadm list -a` 找到对应的 `##template.*` 源修改；模板优先于符号链接候选。`yadm.alt-copy=true` 与模板处理都会覆盖普通目标，执行 `yadm alt` 前先核对目标及相关配置。
- **探测事实与本机覆盖**：`local.*` 仅表示本机覆盖值；未设置时按系统事实自动探测（OS/架构来自 `uname`，发行版来自 `/etc/os-release`，WSL 识别为 `os.WSL`）。
- **克制条件与角色**：不维护固定主机清单，不为假想场景预建 `class`。条件越多越容易改变候选得分，只添加表达真实差异所需的条件。
- **清理口径**：若 `class` 仅重复自动探测到的 OS 或发行版，视为冗余并在相关任务中提出清理；不主动批量重构现有 `hostname` 变体。

## `yadm config` 存储路由

- `yadm config yadm.*`：写入 `~/.config/yadm/config`（yadm 自身配置，不含 transcrypt 凭据）。
- `yadm config local.{class,arch,os,hostname,user,distro,distro-family}`：由 yadm 自动路由到本机 `repo.git/config`，不随远程同步；手动写入 `~/.config/yadm/config` 不会被 `local.*` 生效读取。
- `yadm gitconfig`：读写 `repo.git/config` 中的 Git 配置。

始终查询有效值；若行为与预期不符，以当前安装的 `/usr/bin/yadm` 与 [yadm 官方源码](https://github.com/yadm-dev/yadm) 为准。
