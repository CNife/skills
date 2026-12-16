# macOS 平台规范

## 已装与溯源查询

- Homebrew：`brew list --formula`、`brew list --cask`
- Mac App Store：`mas list`
- 应用程序与桌面入口：核查 `/Applications/<App>.app` 与 `~/Applications/<App>.app`
- `.pkg` 记录：`pkgutil --pkgs | grep -i <keyword>`（根路径查 `pkgutil --pkg-info <pkg-id>` 的 `volume` 与 `location`，文件清单用 `pkgutil --only-files --files <pkg-id>`）
- **Bundle ID**：对 GUI 应用运行 `mdls -name kMDItemCFBundleIdentifier /Applications/<App>.app`，后续扫描 `~/Library/*` 时以 Bundle ID（`<id>`）与应用名双键检索

## L1 安装渠道顺序

1. **Homebrew Formula（CLI 首选）**与 **Homebrew Cask（GUI 首选，高于 Mac App Store）**：核实精确包名后用 `brew install <formula>` 或 `brew install --cask <cask>`。
2. **Mac App Store（独占补充）**：仅用于 App Store 独占应用（如 Xcode 或深度系统集成应用）。本机装有 `mas` 时用 `mas search <keyword>` 核实 ID 后 `mas install <id>`；无 `mas` 或受登录态限制时，给出准确应用名提示用户在 App Store 安装。

## L4 预编译包与 Gatekeeper

- **`.dmg` 镜像**：用 `hdiutil attach <file.dmg> -nobrowse` 挂载，复制 `.app` 到 `/Applications/`，完成后 `hdiutil detach <mount-point>` 卸载镜像，并将下载的 `.dmg` 移入回收站。
- **`.pkg` 安装器**：提权运行 `sudo installer -pkg <file.pkg> -target /`，安装后记录 `pkgutil --pkgs` 对应的 receipt ID 供后续溯源。
- **Gatekeeper / quarantine**：遇未公证应用拦截时，保持隔离属性原样，向用户说明来源与安全风险，请用户在「系统设置 → 隐私与安全性」手动放行或明确授权。

## 卸载、高危清空与回收站

### 高危清空卸载：`brew uninstall --cask --zap`

`--zap` 会按 Cask 的 `zap` stanza 清空配置与 `Application Support` 数据。

- **展开命令**：运行 `brew cat --cask <name>`（`brew info --cask` 不显示 `zap` 路径），读取 `zap` 与 `uninstall` stanza 中的 `trash:`、`delete:`、`launchctl:` 等全部路径。
- **默认安全替代**：执行普通 `brew uninstall --cask <name>`，再按确认清单逐项移入回收站。
- **启用条件**：仅在用户明确批准全部 `zap` 路径时才附带 `--zap`。

### 停后台项、原路卸载与回收站

- **退出进程并停后台项**：退出前台应用（`osascript -e 'quit app "<App>"'`），检查 `~/Library/LaunchAgents`、`/Library/LaunchAgents`、`/Library/LaunchDaemons` 中匹配 `<id>` 或应用名的 plist，按域停用后再移除：
  - 用户级：`launchctl bootout gui/$(id -u) <plist>`
  - 系统级：`sudo launchctl bootout system <plist>`
  - 注册了登录项时，提醒用户在「系统设置 → 通用 → 登录项」核查。
- **原路卸载**：
  - Formula：`brew uninstall <formula>`；随后用 `brew autoremove --dry-run` 列出可清孤儿依赖，经确认后再跑 `brew autoremove`。
  - Cask：按上方「高危清空卸载」结论执行。
  - App Store 或手工 `.app`：装有 `mas` 时先 `mas uninstall --dry-run <id>` 核对再 `sudo mas uninstall <id>`；手工 `.app` 用平台回收站命令移出 `/Applications/<App>.app`（需管理员权限时由用户确认处理）。
  - `.pkg`：优先用应用自带官方 uninstaller；手工卸载时先通过 `pkgutil --pkg-info <pkg-id>` 拼接根路径，仅对 `pkgutil --only-files --files <pkg-id>` 列出的文件经确认后移入回收站，再仅对归属该应用的空目录执行 `rmdir`（跳过系统共享目录），最后 `sudo pkgutil --forget <pkg-id>`。
- **回收站命令**：优先使用原生 `/usr/bin/trash`（macOS 14+ 内置，或 Homebrew `macos-trash` 提供的 `trash`），次选 `trash-put`；两者均不可用时暂停，提示用户安装 `trash` 或手动移入废纸篓。

## 残留路径地图

| 级别 | macOS 典型路径 |
|---|---|
| **A** | `~/Library/Caches/<id\|app>`、`~/Library/Logs/<app>`、`~/Library/Saved Application State/<id>.savedState`、`~/Library/HTTPStorages/<id>`、`~/Library/WebKit/<id>`、`~/Library/LaunchAgents/<id>*.plist` |
| **B** | `~/Library/Preferences/<id>*.plist`、`~/.zprofile` 中的该应用片段 |
| **C** | `~/Library/Application Support/<app\|id>`、`~/Library/Containers/<id>`、`~/Library/Group Containers/*<id>*`、`~/Library/Application Scripts/<id>`、Keychain 凭据（提示用户在「钥匙串访问」手动核删） |
