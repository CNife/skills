# Alternates 与配置边界

## Alternates 细则

- **模板与覆盖**：若目标由模板生成，从 `yadm list -a` 找到对应的 `##template.*` 源修改；模板优先于符号链接候选。`yadm.alt-copy=true` 与模板处理都会覆盖普通目标，执行 `yadm alt` 前先核对目标及相关配置。
- **探测事实 vs 本机覆盖**：`local.*` 是本机覆盖值，不是自动探测结果；键未设置时按系统事实判断（OS/架构来自 `uname`，发行版来自 `/etc/os-release`，WSL 识别为 `os.WSL`）。
- **克制条件与角色**：不维护固定主机清单，不为假想场景预建 `class`。条件越多越容易改变候选得分，只添加表达真实差异所需的条件。
- **清理口径**：若 `class` 仅重复自动探测到的 OS 或发行版，视为冗余并在相关任务中提出清理；不主动批量重构现有 `hostname` 变体。

## 配置边界

- `yadm config yadm.*`：写入 `~/.config/yadm/config`（yadm 自身配置，不含 transcrypt 凭据）。
- `yadm config local.{class,arch,os,hostname,user,distro,distro-family}`：由 yadm 路由到本机 `repo.git/config`，不随远程同步；不要把 `local.*` 写进 `~/.config/yadm/config` 当跨机配置，那里的值不会被 `local.*` 生效读取。
- `yadm gitconfig`：读写 `repo.git/config` 中的 Git 配置（查询单键用 `yadm gitconfig --get <key>`）。

查询有效值而不是从文件副本推断；行为无法解释时，以当前安装的 `/usr/bin/yadm` 与 [yadm 官方源码](https://github.com/yadm-dev/yadm) 为准。
