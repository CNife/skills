---
name: setup-repo
description: 新建本地工作区并配好工程技能文档；已有仓库则只补配置。
disable-model-invocation: true
---

# 仓库搭建

把一次任务落成可工作的仓库：先搭骨架，再配好工程技能读的配置。

## 入口分流

- 目标目录已有 `.git`：直接走「阶段二」。
- 目标目录不存在或为空：依次走「阶段一」→「阶段二」。
- 目标目录已存在且非空、但没有 `.git`：停下确认。若新开独立工作区，另换空路径走「阶段一」；若要就地纳管现有代码，经用户确认后原地 `git init -b main` 再走「阶段二」，不覆盖已有文件。

## 阶段一：搭建工作区

### 访谈

一次问清；调用里已经给出的不重复问。

| 问题 | 规则 |
|---|---|
| 目标 + 目录名 | 一句话目标；没给目录名就按目标生成 kebab-case |
| 位置 | 无默认值；没给就问，接受 `~/...` 并展开成绝对路径 |
| LICENSE | 问要不要、要哪种；只有明确类型才写 |

### 搭建

1. 建目录并 `git init -b main`。
2. 写四个文件：
   - `README.md`：标题 + 一句话用途。
   - `AGENTS.md`：标题 + 用途 + `## 工作区`，工作区特有约定写在这一节。
   - `.gitignore`：OS/编辑器产物 + `.env`；语言定了再加对应条目。
   - `LICENSE`：仅在访谈里选定时写入选定类型全文。
3. 初始提交：`初始化工作区`。

### 完成标准

工作区干净、当前在 `main`、上述文件非空（未选 LICENSE 时该文件不存在）、已有初始提交。

## 阶段二：配置工程文档

### 先探后问

读现状，不臆测：

- `git remote -v`：判断 GitHub、GitLab，还是无远端。
- `AGENTS.md`、`CLAUDE.md`：是否存在，是否已有 `## 工程技能配置` 或旧版 `## Agent skills` 区块。
- `GLOSSARY.md`、`GLOSSARY-MAP.md`，以及旧名 `CONTEXT.md`、`CONTEXT-MAP.md`。
- `docs/adr/`、`docs/agents/`、`.scratch/`。
- monorepo 信号：`pnpm-workspace.yaml`、`package.json` 的 `workspaces`、多个独立包各有 `src/`。

### 一次确认

按探测结果给出推荐值，用户一句话即可接受；只在真正分叉处补一句解释，探测已定的直接采用。

**Issue 跟踪器**：GitHub 远端推荐 GitHub Issues（`gh`）；GitLab 远端推荐 GitLab Issues（`glab`）；无远端推荐本地 Markdown（`.scratch/`）。选本地 Markdown 或其他本地目录型跟踪器时，一并问明是否纳入 git（不纳入则加入 `.gitignore`）。用户也可指定其他跟踪器（如 Linear、Jira）。

选定 GitHub/GitLab 但仓库没有对应远端：先要仓库 URL，无 `origin` 时 `git remote add origin <url>`，已有其他 `origin` 时先确认改名或 `git remote set-url origin <url>`，再用 `gh repo view` / `glab repo view` 核验能从本目录看到该项目，再继续。

**领域文档布局**：默认单上下文（`GLOSSARY.md` + `docs/adr/`），不额外打扰。只有探测到 monorepo 信号，才问是否改用多上下文 `GLOSSARY-MAP.md`。

发现旧 `CONTEXT.md` / `CONTEXT-MAP.md` 时，提议 `git mv` 迁移为 `GLOSSARY.md` / `GLOSSARY-MAP.md`。

### 写入

按选定的跟踪器写入 `docs/agents/issue-tracker.md`，并读取 `references/domain.md` 写入 `docs/agents/domain.md`：

- GitHub / GitLab / 本地 Markdown：只读取对应的那一份模板（`references/issue-tracker-github.md`、`references/issue-tracker-gitlab.md`、`references/issue-tracker-local.md` 三者取其一）写入 `docs/agents/issue-tracker.md`。本地目录型跟踪器选了不纳入 git 时，同时把对应目录（默认 `.scratch/`）追加到 `.gitignore`。
- 其他跟踪器：按选定工具直接编写 `docs/agents/issue-tracker.md`，写明创建/查看/列表/评论/关闭约定，以及「技能要求『发布到 issue 跟踪器』时」「技能要求『取回相关工单』时」两节。

`docs/agents/` 下只写这两份文件。

### 更新指引

- 若 `CLAUDE.md` 或 `AGENTS.md` 之一已含 `## 工程技能配置` 或旧版 `## Agent skills` 区块，改那一份；若都不含，仅存在其一时改那一份，两者共存时优先改真正承载规则的主文件（跳过仅含 `@AGENTS.md` 等引用指针的文件；分不出主次就问用户）；两者都无时问建哪一个，只建一个。
- 目标文件已有 `## 工程技能配置` 或旧版 `## Agent skills` 区块就原地替换，保留区块外的全部内容；没有就追加到文件末尾。

区块内容：

```markdown
## 工程技能配置

### Issue 跟踪器

<一句话：issue 存在哪里>。详见 `docs/agents/issue-tracker.md`。

### 领域文档

<一句话：单上下文还是多上下文>。详见 `docs/agents/domain.md`。
```

### 收尾

- 由阶段一连贯进来：提交 `配置工程技能文档`。
- 在已有仓库单独执行：列出修改的文件，问用户是否提交，按答复处理。

### 完成标准

`docs/agents/issue-tracker.md` 与 `docs/agents/domain.md` 非空；入口指引含 `## 工程技能配置`；阶段一进来的场景工作区干净。
