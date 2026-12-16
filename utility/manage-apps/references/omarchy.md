# Omarchy Linux 平台规范

仅在 Omarchy Linux（存在 `/usr/share/omarchy` 或 `omarchy` 命令）加载。跨平台降级逻辑、L2–L5 通用规则与 A/B/C 确认门禁见 [../SKILL.md](../SKILL.md)。

## L1 安装渠道顺序

1. **策展安装器（首选）**：先运行 `omarchy install --help` 现查全部策展项（具体单条用法查 `omarchy install <cmd> --help`）。策展项会自动配置主题、默认应用、服务与 bar 插件，命中时优先使用；若还涉及默认应用切换、快捷键或主题微调，协同 `omarchy` 技能。
2. **Arch / OPR 官方仓**：先用 `pacman -Ss <keyword>` 确认精确包名，再用 `omarchy pkg add <pkg...>` 安装（内部封装 `pacman -S --noconfirm --needed`）。
3. **AUR**：官方仓无包时，先用 `yay -Ss <keyword>` 核验包名、维护活跃度与版本（优先正规维护包或官方 `-bin` 避免漫长无谓编译），再用 `omarchy pkg aur add <pkg...>` 安装（内部封装 `yay -S --noconfirm --needed`）。
4. **Web App / TUI 启动器**：需将网站或终端程序封装为独立桌面启动器时，用 `omarchy webapp install` 或 `omarchy tui install`。

## 提权、系统红线与 L4 GUI 补全

- **严禁部分升级**：不执行 `pacman -Sy <pkg>`。若因本地索引过期导致下载 404，提示用户先运行 `omarchy update` 全量同步，再继续安装。
- **不重复套 `sudo`**：`omarchy pkg add`、`omarchy pkg aur add`、`omarchy pkg drop` 内部已处理提权，直接调用。需要手动提权时：有交互终端用 `sudo`；无交互后台环境用 `pkexec` 并通过 `omarchy-shell -q omarchy.polkit expect "${cmd[*]}" "<reason>"` 声明原因。
- **只读保护**：`/usr/share/omarchy/` 只读不改，需要了解某个 `omarchy` 命令细节时用 `cat "$(command -v omarchy-...)"` 直接读源码。
- **L4 GUI 入口补全**：手动落盘到 `~/.local/opt/<app>` 的 AppImage 或预编译 GUI，按需在 `~/.local/share/applications/<app>.desktop` 补全桌面启动器（图标放 `~/.local/share/icons/`）。

## 卸载溯源与高危拦截

### 溯源命令

- 策展移除列表：`omarchy remove --help`
- 二进制归属包：对 `which -a <bin>` 返回的全部候选路径（尤其 `/usr/bin/*`，防 `mise` shim 遮蔽）逐一执行 `pacman -Qo <path>`
- 已装包检索：`pacman -Qs <keyword>`；AUR / 外部包清单：`pacman -Qm`
- Web App / TUI 启动器：检查 `~/.local/share/applications/` 中对应 `.desktop` 文件

### `omarchy remove` 高危核查（执行前必做）

部分 `omarchy remove` 命令会硬编码删除用户模型、存档或本地数据（例如 `omarchy remove ai ollama` 会清空所有模型，`omarchy remove gaming steam` 会删除整个游戏库）。

调用任何 `omarchy remove <...>` 前：
1. 运行 `cat "$(command -v omarchy-remove-...)"` 核查脚本内所有 `rm` 与卸载目标。
2. 将脚本内置删除路径全部归入 A/B/C 确认清单展示给用户。
3. 若用户只想删除本体并保留数据，改用 `omarchy pkg drop <pkg...>`，再按确认清单逐项清理。

### 原路卸载、停服务与回收站

- **先停服务**：检查 `systemctl --user list-unit-files '*<app>*'` 与 `systemctl list-unit-files '*<app>*'`，先 `disable --now` 停用并关闭自启，再清理 unit 文件。
- **卸载包**：`omarchy pkg drop <pkg...>`（底层执行 `pacman -Rns --noconfirm`，连带移除孤儿依赖，不触碰 `$HOME` 下用户文件）。
- **卸载 Web App / TUI**：`omarchy webapp remove <name>` / `omarchy tui remove <name>`。
- **平台回收站命令**：统一使用 `trash-put`（`trash-cli`）移入回收站，禁止对用户态残留使用 `rm -rf`。

## 残留路径地图

扫描时结合应用名与包名检查以下位置，按 A/B/C 分级汇报：

| 分级 | 典型路径 |
|---|---|
| **A 类（低风险 · 可重建）** | `~/.cache/<app>`、`~/.local/state/<app>`、`~/.local/share/applications/<app>*.desktop`、`~/.config/systemd/user/<app>*.service`、`~/.config/autostart/<app>*.desktop` |
| **B 类（中风险 · 配置偏好）** | `~/.config/<app>`、`~/.bashrc` / `~/.zshrc` / `~/.config/uwsm/env.d/` / `~/.config/hypr/` 中该应用片段、`~/.config/mise/config.toml` 条目（核查 `yadm list -a` 标记受管项） |
| **C 类（高风险 · 不可逆数据）** | `~/.local/share/<app>`、本地数据库、下载的 AI 模型权重（如 `~/.ollama`、`~/.cache/huggingface` 等按应用核查）、工作区与游戏存档 |
