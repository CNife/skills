---
name: setup-repo
description: 定义适合 agent 开发的规范仓库状态（骨架、门禁、交付、AGENTS.md、领域资产），并在空仓新建或旧仓校准时向该状态收敛。
disable-model-invocation: true
---

# 仓库搭建

定义适合 agent 开发的规范仓库状态。技能只给标准，探测现状、选择做法与验证落地由 agent 自主完成。

## 规范状态

1. **基础骨架**：Git 仓库（默认 `main`）、`README.md`（定位与一句话用途）、`.gitignore`（OS/编辑器产物、`.env`、构建缓存与密钥），明确需求时配 `LICENSE`。
2. **偏好技术栈优先**：AI 选型优先向潭渊偏好的技术栈靠拢；已有仓库已有技术栈与配置则沿用，不强行迁移。
   - **Python**：`uv` 管理依赖（禁止 pip）、`ruff` 格式化与 lint、`pytest` 测试、单文件脚本用 PEP 723 内联依赖。
   - **JS / TS**：Bun 作为运行时、包管理与测试（`bun test`）、TypeScript；新仓库默认 `oxlint` + `oxfmt`，已有仓库沿用既有配置（Prettier + ESLint / Biome 等）。
   - **任务入口**：用 `just` 取代 `make`。
   - 全局 `AGENTS.md` 已规定的通用约定（提交信息、删除文件等）不重复写入。
3. **分级工程门禁及生效验证**：按偏好技术栈与仓库现状配置静态检查、测试、pre-commit 与 CI；空仓且技术栈未定时暂不硬塞。底层原子命令保持单一真源（如 `justfile` / `package.json`），本地收敛为**`check-fast` / `check-full` 一对入口**：
   - **提交门禁（`pre-commit` → `check-fast`，秒级）**：仅运行确定性、低延迟的静态检查（format / lint / 轻量语法检查），优先仅扫暂存区变更文件（小仓且耗时 < 2 秒时允许全仓扫描）；不把集成测试、E2E 测试或语义审阅放入 `pre-commit`，保证 Agent 高频提交的快速反馈闭环；默认不配 `pre-push` 钩子。
   - **全量门禁（推送/合入前 → `check-full`）**：仅包含确定性全量门禁（全仓静态检查、类型检查、lint 与完整测试套件，含集成/E2E），保证本地验证与 CI 确定性校验面一致；非确定性外部巡检不并入 `check-full`。Push-to-Main 与纯本地仓库在推送或收尾前显式运行 `check-full` 兜底；语义审阅归入 PR 或推送前阶段，默认使用 `/check` 技能。
   - **CI 并行拆分**：远端 CI 按职责拆为并行 job，分别调用单一真源中的原子命令，保留故障隔离、原生工具缓存与 PR 行内注释；不在 CI 中将全部检查合并为单个串行 step。
   - **三层 CI 门禁与分支保护分层**：
     - **确定性代码门禁**（静态检查、lint、主平台测试/race）→ PR 必过；PR 模式由远端 CI 配合分支保护规则承担权威合入底线。
     - **非确定性外部巡检**（漏洞数据库扫描如 `govulncheck` / 依赖 CVE / 外网探测）→ 独立 job + 定时巡检，不串联在测试前，默认不设为 PR 必过阻断。
     - **昂贵跨平台与发版打包验证**（高排队 runner 如 macOS、全平台交叉编译、容器镜像构建与 smoke）→ 放发版 tag、定时巡检、手动触发或按打包配置路径触发，默认不阻塞普通 PR。
   - **验证生效**：本地实际运行 `check-fast`、`check-full` 与 `pre-commit` 钩子并确认退出码；CI 需在远端触发并确认运行结果；钩子激活方式可复现（如 `.githooks/pre-commit` + `core.hooksPath` 写入安装步骤或 `AGENTS.md`），新克隆能恢复。
4. **交付与版本规范**：按仓库已有约定探测并沿用，缺失时询问并写入 `AGENTS.md`。
   - **交付方式**：PR（功能分支 + PR）/ MR（GitLab）/ Push-to-Main（直接提交推送默认分支，优先于全局默认规则）/ local（仅本地提交不推）。
   - **版本与发版**：是否需要版本号（SemVer 等）、如何发版（tag / GitHub Release / npm / 不发）、如何检查发版（版本号与 tag/Release 一致、远端分支同步等可执行核对步骤）。
5. **唯一入口指引（`AGENTS.md`）**：仅维护根目录 `AGENTS.md`（旧仓若存在 `CLAUDE.md` 则在确认后迁入 `AGENTS.md`），保持精简——只写工作区特有约定、验证命令与带触发条件的按需指针，不复述全局规则或环境可查内容。最小参考骨架：

```markdown
# <项目名>

<一句话用途与技术栈。>

## 工作区

- <构建、`check-fast` / `check-full` 与 pre-commit 约定>
- <交付方式与版本/发版约定>

## 领域与架构

- <单上下文写根目录 `GLOSSARY.md`，多上下文写 `GLOSSARY-MAP.md`>：探索代码、讨论概念或命名（代码、测试、issue）前先读（缺失则跳过），沿用词表术语并避开禁用同义词；新术语或用词冲突按 `domain-modeling` 当场确认并更新。
- 组件边界、不变量与架构决策以 `.ael/` 为准（`ael map` / `ael contract <file>`）。
```

   纯脚本或无独立业务领域的工具仓，可将「领域与架构」缩为一条按需懒创建指针。

6. **领域与决策资产**：
   - **优先接入 AEL**：已接入 `.ael/` 的仓库，组件边界、不变量与架构决策以 AEL 为准，不再建 `docs/adr/`；未接入的仓库建议接入。
   - **术语表**：`GLOSSARY.md`（单上下文）或 `GLOSSARY-MAP.md`（多上下文）懒创建，由 `domain-modeling` 维护；消费指引直接写入 `AGENTS.md`，不单独维护 `docs/agents/domain.md`。
   - **旧仓清理**：探测到历史 `docs/agents/domain.md` 或 `CONTEXT.md` 旧指针时，将有效规则并入 `AGENTS.md` 并移除 `docs/agents/domain.md`。
