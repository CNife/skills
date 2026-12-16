# macOS 平台规范

仅在 macOS（`uname -s` 为 `Darwin`）加载。跨平台降级逻辑、L2–L5 通用规则与 A/B/C 确认门禁见 [../SKILL.md](../SKILL.md)。

## L1 安装渠道顺序

1. **Homebrew Formula（CLI 首选）**：先用 `brew search <keyword>` 与 `brew info <formula>` 核实包名与依赖，再执行 `brew install <formula>`。
2. **Homebrew Cask（GUI 首选）**：当应用同时存在于 Homebrew Cask 与 Mac App Store 时，优先 Homebrew Cask（自动化稳定、版本与卸载路径透明）。先用 `brew search --cask <keyword>` 与 `brew info --cask <cask>` 核实，再执行 `brew install --cask <cask>`。
3. **Mac App Store（独占补充）**：仅当应用为 App Store 独占（如 Xcode 或部分深度系统集成应用）时采用。若已安装 `mas`，用 `mas search <keyword>` 核实 ID 后执行 `mas install <id>`；未安装 `mas` 或受登录态限制时，给出准确应用名提示用户在 App Store 安装。

## 平台回收站命令

macOS 默认无 `trash-put`。移入回收站时优先使用原生 `/usr/bin/trash`（macOS 14+ 内置，或 Homebrew `macos-trash` 提供的 `trash`），次选 `trash-put`；若两者均不可用，停下提示用户处理，绝不静默退回 `rm -rf`。

## L4 预编译包与 Gatekeeper 规范

- **`.dmg` 镜像**：用 `hdiutil attach <file.dmg> -nobrowse` 挂载，将 `.app` 复制到 `/Applications/`，完成后务必 `hdiutil detach <mount-point>` 卸载镜像，并将下载的 `.dmg` 移入回收站。
- **`.pkg` 安装器**：执行前可用 `pkgutil --expand` 或审阅官方来源确认内容；提权运行 `sudo installer -pkg <file.pkg> -target /` 后，记下 `pkgutil --pkgs` 对应的 receipt ID 以便后续卸载溯源。
- **Gatekeeper / quarantine**：若未公证应用被系统拦截，不静默执行 `xattr -dr com.apple.quarantine`，先向用户说明来源与安全风险，由用户确认或在「系统设置 → 隐私与安全性」手动放行。

## 卸载溯源与高危拦截

### 溯源命令

- Homebrew：`brew list --formula`、`brew list --cask`
- Mac App Store：`mas list`
- 应用程序目录：`ls /Applications ~/Applications`
- `.pkg` 安装记录：`pkgutil --pkgs | grep -i <keyword>`（根路径查 `pkgutil --pkg-info <pkg-id>` 的 `volume` 与 `location`，文件清单用 `pkgutil --only-files --files <pkg-id>`）
- **获取精确 Bundle ID**：对 GUI 应用运行 `mdls -name kMDItemCFBundleIdentifier /Applications/<App>.app`，后续扫描 `~/Library/*` 时以 Bundle ID 与应用名双键检索，避免按模糊名称误伤无关应用。

### `brew uninstall --zap` 高危核查（执行前必做）

`brew uninstall --cask --zap` 会静默执行 Cask 定义的 `zap` stanza，直接清空配置与 `Application Support` 数据。

1. 未经用户确认，禁止直接加 `--zap`。
2. 卸载 Cask 前先运行 `brew cat --cask <name>`，核查 `zap` 与 `uninstall` stanza 中的 `trash:`、`delete:`、`launchctl:` 等全部路径，归入 A/B/C 确认清单展示给用户（`brew info --cask` 不输出 `zap` 路径，不能替代）。
3. 若用户仅同意删除本体或 A 类缓存，执行普通 `brew uninstall --cask <name>`，再按确认清单逐项移入回收站。

### 原路卸载与停后台项

- **先退出进程并停用后台项**：退出前台应用（`osascript -e 'quit app "<App>"'`），检查 `~/Library/LaunchAgents`、`/Library/LaunchAgents`、`/Library/LaunchDaemons` 中匹配 Bundle ID 或应用名的 plist，按域停用后再移除：
  - 用户级：`launchctl bootout gui/$(id -u) <plist>`
  - 系统级：`sudo launchctl bootout system <plist>`
  - 若注册了登录项，提醒用户在「系统设置 → 通用 → 登录项」核查。
- **原路卸载**：
  - Formula：`brew uninstall <formula>`；随后运行 `brew autoremove --dry-run` 查看可清理的孤儿依赖，确认后再跑 `brew autoremove`。
  - Cask：`brew uninstall --cask <cask>`（仅在用户明确批准全部 `zap` 路径时才附带 `--zap`）。
  - App Store 或手工 `.app`：若装有 `mas` 可先 `mas uninstall --dry-run <id>` 核对再 `sudo mas uninstall <id>`；手工 `.app` 用平台回收站命令移出 `/Applications/<App>.app`（系统级应用若需管理员权限则由用户确认处理）。
  - `.pkg`：优先使用应用自带官方 uninstaller；手工卸载时先通过 `pkgutil --pkg-info <pkg-id>` 拼接根路径，仅对 `pkgutil --only-files --files <pkg-id>` 列出的文件经确认后移入回收站，再仅对确认归属该应用的空目录执行 `rmdir`（绝不触碰 `/usr/local/bin`、`/Applications`、`/Library` 等共享目录），最后执行 `sudo pkgutil --forget <pkg-id>`。

## 残留路径地图

优先用 `CFBundleIdentifier`（下称 `<id>`）与应用名双键检索，按 A/B/C 分级汇报：

| 分级 | 典型路径 |
|---|---|
| **A 类（低风险 · 可重建）** | `~/Library/Caches/<id\|app>`、`~/Library/Logs/<app>`、`~/Library/Saved Application State/<id>.savedState`、`~/Library/HTTPStorages/<id>`、`~/Library/WebKit/<id>`、`~/Library/LaunchAgents/<id>*.plist` |
| **B 类（中风险 · 配置偏好）** | `~/Library/Preferences/<id>*.plist`、`~/.config/<app>`、`~/.zshrc` / `~/.zprofile` 中该应用片段、`~/.config/mise/config.toml` 条目（核查 `yadm list -a` 标记受管项） |
| **C 类（高风险 · 不可逆数据）** | `~/Library/Application Support/<app\|id>`、`~/Library/Containers/<id>`、`~/Library/Group Containers/*<id>*`、`~/Library/Application Scripts/<id>`、Keychain 凭据（涉及 Keychain 时提示用户在「钥匙串访问」手动核删） |
