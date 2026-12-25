# Agent 入口、领域资产与旧仓清理

## 根目录 `AGENTS.md` 最小参考骨架

仅维护根目录 `AGENTS.md`，保持精简，只写工作区特有约定、验证命令与带触发条件的按需指针：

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

## 领域与架构资产

- **优先接入 AEL**：已接入 `.ael/` 的仓库，组件边界、不变量与架构决策以 AEL 为准，不再建 `docs/adr/`；未接入的业务或复杂代码仓建议接入。
- **术语表**：`GLOSSARY.md`（单上下文）或 `GLOSSARY-MAP.md`（多上下文）懒创建，由 `domain-modeling` 维护；消费指引直接写入 `AGENTS.md`，不单独维护 `docs/agents/domain.md`。

## 旧仓迁移与清理

- 探测到 `CLAUDE.md` 时，经确认后将其有效条目迁入 `AGENTS.md` 并移除冗余入口。
- 探测到历史 `docs/agents/domain.md` 或 `CONTEXT.md` 旧指针时，将有效规则并入 `AGENTS.md` 并移除 `docs/agents/domain.md`。
