# Omarchy Linux 平台规范

## 提权规范

`omarchy pkg add`、`omarchy pkg aur add`、`omarchy pkg drop` 在交互终端（PTY）执行：内部 sudo 需要现场输入密码，非交互调用会卡在 sudo/polkit 等待。需独立提权时：交互终端用 `sudo`；无交互后台用 `pkexec`，先执行 `omarchy-shell -q omarchy.polkit expect "${cmd[*]}" "<reason>"` 声明原因。

## 已装与溯源查询

- 策展安装/移除列表：`omarchy install --help`、`omarchy remove --help`
- 二进制归属包：对 `which -a <bin>` 返回的全部候选路径（尤其 `/usr/bin/*`，防 `mise` shim 遮蔽）逐一执行 `pacman -Qo <path>`
- 已装包检索：`pacman -Qs <keyword>`、`pacman -Q <pkg>`；AUR / 外部包清单：`pacman -Qm`
- Web App / TUI 与桌面入口：检查 `~/.local/share/applications/` 中对应 `.desktop` 文件

## L1 安装渠道顺序

1. **策展安装器（首选）**：运行 `omarchy install --help` 现查全部策展项（单条用法查 `omarchy install <cmd> --help`），命中即用；涉及默认应用切换、快捷键或主题微调时加载 `omarchy` 技能。
2. **Arch / OPR 官方仓**：用 `pacman -Ss <keyword>` 确认精确包名，再用 `omarchy pkg add <pkg...>` 安装。安装一律保持全量同步；遇本地索引过期导致 404 时，提示用户先跑 `omarchy update` 全量同步再装。
3. **AUR**：官方仓无包时，用 `yay -Ss <keyword>` 核验包名、维护活跃度与版本（优先正规维护包或官方 `-bin`），再用 `omarchy pkg aur add <pkg...>` 安装。
4. **Web App / TUI 启动器**：需将网站或终端程序封装为独立桌面应用时，用 `omarchy webapp install` 或 `omarchy tui install`。

## L4 桌面入口

落盘于 `~/.local/opt/<app>` 的 AppImage 或预编译 GUI，按需在 `~/.local/share/applications/<app>.desktop` 补全桌面启动器（图标放 `~/.local/share/icons/`）。

## 卸载、高危清空与回收站

### 高危清空卸载：`omarchy remove`

部分 `omarchy remove` 脚本会直接删除模型、存档或本地数据。

- **展开命令**：运行 `cat "$(command -v omarchy-remove-...)"`（带位置参数的命令如 `omarchy remove browser <name>` 对应无参脚本 `omarchy-remove-browser`），逐行核查其中所有 `rm`、`omarchy pkg drop` 及被调用子脚本的删除目标。
- **默认安全替代**：用户要保留数据时，改用 `omarchy pkg drop <pkg...>` 卸载本体，再按确认清单逐项清理。
- **启用条件**：仅在用户确认脚本内全部删除路径后才执行 `omarchy remove`。

### 停服务、原路卸载与回收站

- **停服务**：查 `systemctl --user list-unit-files '*<app>*'` 与 `systemctl list-unit-files '*<app>*'`，先 `disable --now` 停用并关闭自启，再清理 unit 文件。
- **卸载包**：`omarchy pkg drop <pkg...>`（底层 `pacman -Rns --noconfirm`，连带移除孤儿依赖，保留 `$HOME` 下用户文件）。
- **卸载 Web App / TUI**：`omarchy webapp remove <name>` / `omarchy tui remove <name>`。
- **回收站命令**：`trash-put`。

## 残留路径地图

结合应用名与包名扫描以下平台路径：

| 级别 | Omarchy 典型路径 |
|---|---|
| **A** | `~/.cache/<app>`、`~/.cache/yay/<pkg>`、`~/.local/state/<app>`、`~/.local/share/applications/<app>*.desktop`、`~/.config/systemd/user/<app>*.service`、`~/.config/autostart/<app>*.desktop` |
| **B** | `~/.config/<app>`、`~/.bashrc` / `~/.zshrc` / `~/.config/uwsm/env.d/` / `~/.config/hypr/` / `~/.config/mimeapps.list` 中的该应用片段 |
| **C** | `~/.local/share/<app>`、按应用核查的模型目录（如 `~/.ollama`、`~/.cache/huggingface`） |
