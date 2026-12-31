# 移出追踪、Pull 冲突与跨机同步

## 移出追踪与忽略本机变更

“本机不跟随某条受管路径”有三种互不等价的表达，先按目标选择：

1. **本机暂时不跟随（默认）**：`(cd "$HOME" && yadm update-index --skip-worktree -- <path>)`。保留追踪与本机内容，忽略本机后续改动，pull 不覆盖，无需改忽略文件。
2. **彻底移出追踪并保留本机文件**：`(cd "$HOME" && yadm rm --cached -- <path>)`。因 `yadm status` 默认 `-uno` 隐藏未跟踪文件，**默认无需修改 `~/.config/yadm/ignore`**；仅当用户明确要求防止误 `yadm add` 时才追加到 `~/.config/yadm/ignore`（由 `yadm gitconfig core.excludesfile '~/.config/yadm/ignore'` 生效，不新建 `~/.gitignore`），并用 `yadm check-ignore -v -- <path>` 验证。
3. **按机器存在真实差异**：拆为 `##default` 与 `##hostname.*`/`##distro.*` alternates，保持追踪。

**跨机后果与 `##` 变体解绑**：`rm --cached` 生成删除提交，推送后其他机器 `pull` 时无本地改动的同名文件会被删除，有本地改动则 `pull` 中止。

- 若被移出的是 `##` 变体（例如 `foo##default`、`foo##os.Darwin`），目标路径 `foo` 是指向变体的符号链接。**在每台需要保留本机内容的机器执行 `yadm checkout`/`pull` 之前**，先用同目录临时文件将符号链接解绑为独立普通文件并校验：
  ```bash
  tmp=$(mktemp "$(dirname "<target>")/.untrack.XXXXXX") && cp -Lp "<target>" "$tmp" && mv -f "$tmp" "<target>" && test ! -L "<target>" -a -f "<target>"
  ```
  未验证 `! -L` 直接 `pull` 会删掉源变体并留下悬空链接，导致该机原内容丢失。
- 若用户要求“先把当前版本同步到各机，再停止追踪”，分两次提交：先提交内容并推送，等各机 pull 到位，再提交移出追踪。

## 跨机核对与同步

1. `(cd "$HOME" && yadm fetch origin && yadm log --stat --oneline origin/main -20)`：按提交内容与 `##hostname.*`/`##distro.*` 后缀判断改动的落点机器。
2. 不会随仓库自动同步的三项：`local.*`（`repo.git/config` 本地覆盖）、transcrypt 凭据、单机未跟踪文件。
3. 核对或同步其他机器时，可通过 `ssh cnife.work-pc` / `ssh cnife.home-pc` / `ssh cnife.macbook` 查询远端 `yadm` 状态或通过 `obelisk` 查远端历史。
4. **MacBook 非交互 SSH 同步**：`cnife.macbook` 的 HTTPS remote 在非交互 SSH 下无法读取 macOS Keychain（报 `could not read Username for 'https://github.com': Device not configured`），且未配 GitHub SSH 公钥。
   - 先核对 MacBook 本地 `yadm rev-parse origin/main` 是否已等于目标最新提交；已一致则直接 `(cd "$HOME" && yadm merge --ff-only origin/main)`，无需联网。
   - 若远端 `origin/main` 落后于目标提交，用 bundle 传输：
     1. 本机：`(cd "$HOME" && yadm bundle create /tmp/yadm-sync.bundle <macbook-head>..main)` 并传至 `cnife.macbook:/tmp/yadm-sync.bundle`。
     2. MacBook：`(cd "$HOME" && yadm fetch /tmp/yadm-sync.bundle main:refs/remotes/origin/main && yadm merge --ff-only origin/main)`。
     3. 完成后清理双端 `/tmp/yadm-sync.bundle`。

## `yadm pull` 常见阻断与类型变更

- **未跟踪文件将被覆盖（`untracked working tree files would be overwritten`）**：常见于他机刚将某配置纳入追踪、本机已有同名未跟踪文件。先用 `diff` 对比本机文件与 `origin/main:<path>`；无本机独有改动或用户已明确授权同步该机时，先备份移至 `/tmp` 再执行 `yadm pull --ff-only`，完成后一并汇报备份路径与差异，减少中途反复停顿。
- **本地已追踪改动冲突（`local changes to the following files would be overwritten`）**：保留现场并列出冲突文件与具体 diff，与用户确认取舍，不擅自 `checkout`/`reset` 覆盖。
- **状态出现 `T`**：pull 后 `yadm status --short` 出现 `T`，表示本机该路径与 `HEAD` 文件类型不同（普通文件与符号链接互换），按 [alternates.md](alternates.md) 处理。
