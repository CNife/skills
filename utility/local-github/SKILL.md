---
name: local-github
description: 查 GitHub 仓库的代码、文件或目录结构时，从本地 ~/github 参考库读取，不用 curl 抓远端文件；~/github 参考库的克隆、同步、路径查询与按会话记录清理也加载此技能。
---

# Local GitHub

`~/github` 是参考库：第三方仓库各一份长期本地副本，目录名为规范名 `属主@仓库名`，大小写与 GitHub 一致。读 GitHub 代码走本地副本，可 grep、整目录读、离线使用。

## 拿路径

```bash
~/.agents/skills/local-github/scripts/manage-local-github.py ensure 属主/仓库名
```

stdout 只有本地绝对路径，可直接用于读取；副本缺失时自动浅克隆，诊断写 stderr。完成标准：拿到存在的目录，后续读取都限定在该目录内。

## 命令

| 命令 | 作用 |
| --- | --- |
| `ensure <仓库>` | 给出本地路径：缺则浅克隆，有则直接给且不联网 |
| `ensure --fresh <仓库>` | 已有副本先补史并快进当前分支，再给路径 |
| `path <仓库>` | 只查本地路径，不联网，没有则非零退出 |
| `clone <仓库>` | 显式浅克隆 |
| `sync` | 全库刷新：浅副本先补史，有上游的做快进；默认子命令 |
| `sync --keep-shallow` | 跳过补史，只推进浅副本的 tip |
| `unshallow <仓库>...` / `--all` | 只补史，不刷新代码 |
| `list` | 按上次更新时间列出各副本，标注浅副本与命名、origin 问题 |
| `rename` | 把裸名目录规范成 `属主@仓库名` |
| `prune` | 干跑：列出最近 `--days N`（默认 30）天未使用的副本、受保护跳过项与非 Git 条目 |

`<仓库>` 接受 `属主/仓库名`、`属主@仓库名` 或 GitHub 地址，大小写随意。

## 时机与边界

- **新鲜度不作保证**：副本可能滞后任意久；需要上游最新内容时用 `ensure --fresh`，或直接用 `gh api` 看远端。
- **新副本默认浅克隆**：首次克隆只取默认分支最新一层（`--depth 1 --no-tags`），此时 `git log` 只有 1 个提交；`sync` 或 `unshallow` 补回当前分支完整历史与全部 tag，`sync --keep-shallow` 只推进 tip。
- **只读使用**：禁止修改 `~/github` 下的任何内容；要改代码到库外另建工作副本。`sync` 快进会保留不冲突的未提交改动；冲突时报告「本地改动挡住更新」，领先上游的本地提交只报告，不 reset。
- **根目录**：取 `LOCAL_GITHUB_ROOT` 环境变量，默认 `~/github`。

## 清理未用副本

`prune` 默认干跑，确认后加 `--apply` 逐个用 `trash-put` 移入回收站，没有强删开关。obelisk 未安装、索引刷新失败或 `trash-put` 缺失时非零退出，不会静默降级。清理判断、保护条件与索引路径 → [references/prune.md](references/prune.md)。
