# 技术栈、分级门禁与交付发版落地

## 偏好技术栈与单一任务入口

已有仓库沿用既有技术栈与配置，不强行迁移；新仓按以下偏好选型：

- **Python**：`uv` 管理依赖（禁止 `pip`）、`ruff` 格式化与 lint、`pytest` 测试、单文件脚本采用 PEP 723 内联依赖。
- **JS / TS**：Bun 作为运行时、包管理与测试（`bun test`）、TypeScript；新仓默认 `oxlint` + `oxfmt`，已有仓库沿用既有配置（Prettier + ESLint / Biome 等）。
- **任务入口**：用 `just` 取代 `make`，底层原子命令保持单一真源（如 `justfile` / `package.json`）。
- 全局 `AGENTS.md` 已规定的通用约定（提交信息、删除文件等）不重复写入仓库配置或文档。

## 分级工程门禁

本地从单一真源收敛为 **`check-fast` / `check-full` 一对入口**：

- **提交门禁（`pre-commit` → `check-fast`，秒级）**：仅运行确定性、低延迟静态检查（format / lint / 轻量语法检查），优先仅扫暂存区变更文件（小仓且耗时 < 2 秒时允许全仓扫描）。不把集成测试、E2E 测试或语义审阅放入 `pre-commit`，保证高频提交的快速反馈闭环；默认不配 `pre-push` 钩子。
- **全量门禁（推送/合入前 → `check-full`）**：仅包含确定性全量门禁（全仓静态检查、类型检查、lint 与完整测试套件，含集成/E2E），保证本地验证与 CI 确定性校验面一致；非确定性外部巡检不并入 `check-full`。Push-to-Main 与纯本地仓库在推送或收尾前显式运行 `check-full` 兜底；语义审阅归入 PR 或推送前阶段，默认使用 `/check` 技能。
- **CI 并行拆分**：远端 CI 按职责拆为并行 job，分别调用单一真源中的原子命令，保留故障隔离、原生工具缓存与 PR 行内注释；不在 CI 中将全部检查合并为单个串行 step。
- **三层 CI 门禁与分支保护分层**：
  1. **确定性代码门禁**（静态检查、lint、主平台测试/race）→ PR 必过；PR 模式由远端 CI 配合分支保护规则承担权威合入底线。
  2. **非确定性外部巡检**（漏洞数据库扫描如 `govulncheck` / 依赖 CVE / 外网探测）→ 独立 job + 定时巡检，不串联在测试前，默认不设为 PR 必过阻断。
  3. **昂贵跨平台与发版打包验证**（高排队 runner 如 macOS、全平台交叉编译、容器镜像构建与 smoke）→ 放发版 tag、定时巡检、手动触发或按打包配置路径触发，默认不阻塞普通 PR。
- **验证生效**：本地实际运行 `check-fast`、`check-full` 与 `pre-commit` 钩子并确认退出码；CI 需在远端触发并确认运行结果；钩子激活方式必须可复现（如 `.githooks/pre-commit` + `core.hooksPath` 写入安装步骤或 `AGENTS.md`），新克隆可直接恢复。
- **自定义结构与架构边界守卫（按需）**：有明确模块分层或逃生门防护需求的仓库，按 `ast-grep-lint` 接入 `ast-grep` 规则库与 YAML 元规则；`check-fast` 跑 `ast-grep scan`，`check-full` 与 CI 确定性门禁同时跑 `ast-grep scan` 与 `ast-grep test`。

## 交付与版本规范

按仓库已有约定探测并沿用，缺失时询问潭渊并写入 `AGENTS.md`：

- **交付方式**：PR（功能分支 + PR）/ MR（GitLab）/ Push-to-Main（直接提交推送默认分支，优先于全局默认规则）/ local（仅本地提交不推）。
- **版本与发版**：明确是否需要版本号（SemVer 等）、发版渠道（tag / GitHub Release / npm / 不发），以及可执行的发版核对步骤（版本号与 tag/Release 一致、远端分支同步等）。
