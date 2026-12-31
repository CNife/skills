# 清理参考库副本

## 使用判断

`prune` 根据 obelisk 会话索引判断副本最近 `--days N`（默认 30，最小 1）天内是否被使用：

- 命中任一信号即保留：会话路径、消息工作目录、工具文件路径、命令里的本地路径、`manage-local-github.py ensure/path/clone/unshallow` 参数、可见消息文本中的本地路径。
- 窗口内新建的副本（`.git/config` 或 `.git/HEAD` 时间）也保留。
- 不计入的记录：批量列举、`sync`/`list`/`rename`/`prune` 等维护命令、历史 `trash-put` 操作。
- 单条内容命中 6 个及以上副本的记录不计入；明确含 `ensure`/`clone`/`path`/`unshallow` 的主动操作命令不受该上限约束。

## 保护跳过项

以下副本始终跳过：符号链接；无 origin、非 GitHub 仓库、无法读取分支或工作区状态；分离 HEAD、当前分支无上游、本地提交领先上游、存在额外本地分支、工作区脏、有未跟踪文件。非 Git 条目单列，未纳入清理。

## 选项与依赖

| 选项 | 作用 |
| --- | --- |
| `--days N` | 未使用天数窗口，默认 30，最小 1 |
| `--keep <仓库>` | 始终保留指定副本，可重复 |
| `--apply` | 用 `trash-put -- <路径>` 逐个移入回收站 |
| `--no-refresh` | 跳过 obelisk 索引增量刷新，直接读现有索引并提示库文件修改时间 |
| `-v` / `--verbose` | 展开活跃保留副本的命中时间与信号来源 |
| `--json` | 输出结构化 JSON |

- 默认干跑，列出待清理副本、受保护跳过项、非 Git 条目、手动保留项与预计释放空间；`--apply` 后输出已移入回收站数量与失败项。
- `obelisk` 未安装、索引刷新失败、`trash-put` 缺失、`OBELISK_DB` 指向的文件不存在或读取索引失败时非零退出。
- 索引路径：优先 `OBELISK_DB`（设置后必须存在）；未设置时用 `~/.obelisk/obelisk.sqlite`，该文件不存在再用 `~/.claude/obelisk.sqlite`。
