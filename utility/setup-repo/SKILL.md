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
3. **工程门禁及生效验证**：按偏好技术栈与仓库现状配置 lint / 格式化 / 测试 / pre-commit / CI；空仓且技术栈未定时暂不硬塞。
   - 门禁收敛到**单一 `check` 入口**（如 `bun run check`、`just check`、`uv run ...`），pre-commit 与 CI 共用；
   - **验证生效**：本地实际运行 `check` 与 pre-commit 钩子并确认退出码；CI 需在远端触发并确认运行结果；
   - 钩子激活方式可复现（如 `.githooks/pre-commit` + `core.hooksPath` 写入安装步骤或 `AGENTS.md`），新克隆能恢复。
4. **交付与版本规范**：按仓库已有约定探测并沿用，缺失时询问并写入 `AGENTS.md`。
   - **交付方式**：PR（功能分支 + PR）/ MR（GitLab）/ Push-to-Main（直接提交推送默认分支，优先于全局默认规则）/ local（仅本地提交不推）。
   - **版本与发版**：是否需要版本号（SemVer 等）、如何发版（tag / GitHub Release / npm / 不发）、如何检查发版（版本号与 tag/Release 一致、远端分支同步等可执行核对步骤）。
5. **唯一入口指引（`AGENTS.md`）**：仅维护根目录 `AGENTS.md`（旧仓若存在 `CLAUDE.md` 则在确认后迁入 `AGENTS.md`），保持精简——只写工作区特有约定、验证命令与带触发条件的按需指针，不复述全局规则或环境可查内容。最小参考骨架：

```markdown
# <项目名>

<一句话用途与技术栈。>

## 工作区

- <构建、测试、lint 与 pre-commit 约定>
- <交付方式与版本/发版约定>

## 按需参考

- 业务术语遵循 `GLOSSARY[-MAP].md`（`domain-modeling`）。
- 架构决策与组件边界以 `.ael/` 为准。
```

6. **领域与决策资产**：
   - **优先接入 AEL**：已接入 `.ael/` 的仓库，组件边界、不变量与架构决策以 AEL 为准，不再建 `docs/adr/`；未接入的仓库在差距清单中建议接入。
   - **术语表**：`GLOSSARY[-MAP].md` 懒创建，由 `domain-modeling` 维护；该技能只管词表，不再含 ADR。

## 处理边界

- **空目录**：一次问清缺失的目标（缺目录名按目标生成 kebab-case）、位置（接受 `~/...`）、技术栈（如已知）、`LICENSE` 以及交付与版本/发版约定，建目录并 `git init -b main` 后按规范搭建。
- **已有文件但无 `.git`**：确认另换空路径新建，还是原地 `git init -b main` 纳管，不覆盖已有文件；纳管后按「已有 `.git`」处理。
- **已有 `.git`**：对照「规范状态」列出差距与拟补方案，确认后就地补全；改 `AGENTS.md` 时保留原有非冲突内容。
- **提交**：新建仓库直接提交，完成时停在 `main` 且工作区干净；已有与纳管仓库只列出变更文件，由用户决定是否提交。
