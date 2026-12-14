# 移出追踪、Pull 冲突与跨机核对

## 移出追踪与忽略本机变更

“本机不跟随某条受管路径”有三种互不等价的表达，先按目标选择：

1. **本机暂时不跟随（默认）**：`cd "$HOME" && yadm update-index --skip-worktree -- <path>`。保留追踪与本机内容，忽略本机后续改动，pull 不覆盖，无需改忽略文件。
2. **彻底移出追踪并保留本机文件**：`cd "$HOME" && yadm rm --cached -- <path>`，并将路径登记到受管的 `~/.config/yadm/ignore`（由 `yadm gitconfig core.excludesfile '~/.config/yadm/ignore'` 生效，不新建 `~/.gitignore`）。若本机未配 `core.excludesfile`，先设好再用 `yadm check-ignore -v -- <path>` 验证命中。
3. **本来就该按机器分裂**：拆为 `##default` 与 `##hostname.*`/`##distro.*` alternates，不停止追踪。

**跨机后果与顺序**：`rm --cached` 生成的是删除提交，推送后其他机器 pull 时无本地改动的同名文件会被删除，有本地改动则 pull 中止。若用户要“先把当前版本同步到所有机器，再停止追踪”，分两次提交：先提交内容并推送，等各机 pull 到位，再提交移出追踪。

## 跨机核对

1. `cd "$HOME" && yadm fetch origin && yadm log --stat --oneline origin/main -20`：按提交内容和 `##hostname.*`/`##distro.*` 后缀判断改动的落点机器。
2. 不会随仓库自动到达本机的三项：`local.*`（`repo.git/config` 本地覆盖）、transcrypt 凭据、仅存在于单台机器的未跟踪文件。
3. 需要核对其他机器的实时现场或历史操作时，可直接通过 `ssh cnife.work-pc` / `ssh cnife.home-pc` 查询远端 `yadm` 状态或远端 `obelisk`。若对 MacBook 远程执行 `yadm fetch`/`pull` 报 `could not read Username for 'https://github.com': Device not configured`，原因是 HTTPS remote 在非交互 SSH 下无法读取 macOS Keychain（需在 MacBook 本机执行或将 remote 改为 SSH）。

## `yadm pull` 常见阻断与类型变更

- **未跟踪文件将被覆盖（`untracked working tree files would be overwritten`）**：常见于他机刚把某配置文件纳入追踪、本机磁盘已有同名未跟踪文件。先用 `diff` 对比本机文件与 `origin/main:<path>`，确认无本机独有改动后备份移至 `/tmp`，再执行 `yadm pull --ff-only`。
- **本地已追踪改动冲突（`local changes to the following files would be overwritten`）**：保留现场并列出冲突文件，与用户确认取舍，不擅自 `checkout`/`reset` 覆盖。
- **状态出现 `T`**：pull 后跑 `yadm status --short` 若出现 `T`，说明本机该路径与 HEAD 类型不同（普通文件与符号链接互换），按 [alternates.md](alternates.md) 处理。
