---
name: manage-apps
description: 安装、卸载或彻底清理 Omarchy Linux / macOS 上的软件、CLI 与桌面应用时调用：按系统包管理器优先、mise 统一管理、确认后再降级选源；卸载前全渠道溯源、列分级残留清单并经确认后安全清理。
---

# 管理应用（Omarchy / macOS）

动手前先识别当前平台并读取对应参考（单次运行只加载当前 OS 的参考文件）：

- **Omarchy Linux**（存在 `/usr/share/omarchy` 或 `omarchy` 命令）→ [references/omarchy.md](references/omarchy.md)
- **macOS**（`uname -s` 为 `Darwin`）→ [references/macos.md](references/macos.md)

纠偏：安装时避免直接照抄 README 的 `curl | sh` 或跳过受管渠道裸装，始终现场查询渠道（不凭记忆猜包名）；卸载时按原渠道移除并盘点全部残留，未经确认绝不静默清空配置或数据。

## 安装流程

1. **摸清现场**：识别 OS 并读对应参考；检查目标是否已存在（`which -a <bin>`、`mise ls`、平台包管理器、`/Applications`）。若已有副本或存在 `mise` `(missing)` 声明，先汇报现有来源与版本，由用户决定升级、保留还是迁移渠道，不制造同名阴影副本。
2. **受管渠道安装（L1 → L2，直接执行）**：
   - **L1 系统包管理器与策展安装器**：按平台参考优先查询系统策展安装器与原生包管理器。
   - **L2 `mise` 统一包揽**：L1 无合适包、版本过旧或需跨机版本锁定时，用 `mise search <name>` 核实名称后执行 `mise use -g <tool>`，后端顺位：
     1. 官方 registry / `aqua:`
     2. 发行版后端：`github:<owner>/<repo>`、`gitlab:`、`forgejo:`、`http:`
     3. 生态后端：`pypi:`、`npm:`、`go:`、`cargo:`（`cargo:` 默认启用 `cargo-binstall` 优先拉取预编译二进制；`npm:` 独立目录隔离，不随 Node 版本升级漂移）
     - 若 `~/.config/mise/config.toml` 受 `yadm` 追踪，安装完成后仅提醒配置有变动，不自动提交 `yadm`。
3. **降级确认门禁（L3–L5 与官方安装脚本，未获明确确认停止执行）**：L1 与 L2 均不适用时，先向用户说明跳过上层的具体原因及拟用方案，等明确批复后再按以下层级执行：
   - **L3 独立语言工具链（例外层）**：仅当 `mise` 无法承接（如需要 `--from git+...`、`--with` 注入插件、`--features` 定制编译参数或交互式 postinstall）时采用：
     - Python：`uv tool install`（禁止使用 `pip`）
     - JS/TS：优先 `pnpm add -g` 或 `bun add -g`（独立全局目录，避开 `npm i -g` 绑定当前 `mise` Node 版本目录并在升级 Node 后丢失的问题）；仅无两者时用 `npm i -g`
     - Go：`go install <module>@<rev>`
     - Rust：`cargo install`（有 `cargo-binstall` 时优先）
   - **L4 预编译安装包**：仅当 L1–L3 不可用且无法由 `mise` 的 `github:`/`http:` 后端收编时采用。单文件二进制落 `~/.local/bin`，整包落 `~/.local/opt/<app>` 并软链入口到 `~/.local/bin`；GUI 应用按平台参考落盘。上游仅提供 `curl | sh` 一键脚本时视为黑盒 L4：先下载审阅其写入路径与 shell rc 改动，汇报并获确认后再执行。
   - **L5 源码自行编译（兜底）**：仅当前四层均不可用，或用户明确要求特定分支、补丁、编译选项时采用。源码统一拉到 `~/.local/src/<app>`（严禁在 `~/github` 只读参考库内编译或修改），产物安装到用户态 `~/.local/bin` 或 `~/.local/opt/<app>`。
4. **验证与交付（完成标准）**：确认入口可用（CLI 校验 `command -v <bin>` 与 `--version`；GUI 核实 `.app` 或 `.desktop` 就位），汇报最终层级、渠道与版本；若发生降级，一句说明上层跳过原因；若改动受 `yadm` 追踪文件，附带提醒。

## 卸载流程

1. **全渠道溯源**：逐项核查全部安装来源，找出所有同名副本（防止多份并存只卸一份）：
   - 平台包管理器与策展安装器（见平台参考）
   - `mise ls`
   - 独立工具链：`uv tool list`、`pnpm list -g`、`bun pm ls -g`、`npm list -g --depth=0`、`cargo install --list`、检查 `go env GOBIN` 与 `$(go env GOPATH)/bin`
   - 手工落盘：`which -a <bin>` + `readlink -f`，核查 `~/.local/bin`、`~/.local/opt`、`~/.local/src`、`/usr/local/bin`、`/Applications`
2. **盘点残留并按 A/B/C 分级**：结合平台参考的残留路径地图，扫描本体之外的缓存、日志、配置、数据、自启服务与 shell rc 片段；若本机安装了 `yadm`（`command -v yadm`），用 `yadm list -a` 核对受管项并高亮标记。若拟用自带清空能力的平台命令（`omarchy remove` 或 `brew uninstall --zap`），必须先按平台参考核查其内置删除清单并并入展示：
   - **A 类（低风险 · 可重建）**：程序本体、缓存、日志、临时状态、桌面启动器、自启 unit/plist → 建议一并删除。
   - **B 类（中风险 · 配置偏好）**：独立配置文件/偏好 plist，以及共享配置文件（shell rc、`~/.config/mise/config.toml`、`hypr` 等）中的对应片段/条目 → 询问删留；受 `yadm` 追踪的标注提醒。
   - **C 类（高风险 · 不可逆数据）**：应用数据目录、本地数据库、下载的 AI 模型、工作区、密钥/证书、存档 → 默认保留，仅获明确同意才清理。
3. **确认门禁**：向用户展示拟执行的卸载命令，以及按 A/B/C 分组的具体路径、体积估算与 `yadm` 追踪标记，等待用户明确批复删留范围后再动手。
4. **原路卸载与安全清理**：
   - 先停运行进程与自启后台服务（见平台参考）。
   - 按溯源渠道原路卸载主程序：
     - `mise`：用户批准删本体（A）并移除配置条目（B）时，用 `mise unuse -g <tool>`（若仍有未被 prune 的已装版本再补 `mise uninstall --all <tool>`）；若用户要求保留 `config.toml` 条目只删副本，用 `mise uninstall --all <tool>`。
     - 语言工具链：`uv tool uninstall`、`pnpm remove -g`、`bun remove -g`、`npm uninstall -g`、`cargo uninstall`；`go install` 产物先用 `go version -m <bin>` 核实归属，再按平台回收站命令移出。
   - 清理用户批准删除的残留：
     - **独立文件与目录**（含 `~/.local/opt/<app>`、`~/.local/src/<app>`）：按平台参考的回收站命令移入回收站（仅 `/tmp` 与纯重建缓存除外）。
     - **共享配置文件中的片段**（shell rc、`hypr` 配置等）：只精准编辑移除对应片段，绝不整文件删除；触及受 `yadm` 追踪的文件时仅按确认修改或跳过，不自动提交 `yadm`。
5. **复核与汇报（完成标准）**：确认 `which -a <bin>` 无残留可执行入口、原安装渠道列表中已消失、用户批准清理的路径均已移出，最后分「已删除清单」与「按确认保留清单」两段向用户汇报。
