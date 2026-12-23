---
name: manage-skills
description: 创建或修改 Agent 技能时调用：禁止直接编辑 ~/.agents/skills/，按归属分流到 CNife/skills 全局仓（经 skill-manager 同步）、项目 .agents/skills/ 或拦截第三方技能并报告。
---

# 技能管理

管理技能的创建与修改落点、校验及安装，不涉及技能写作方法；编写或修改技能前先读 `writing-for-agents`。

禁止直接新建或修改 `~/.agents/skills/` 下的文件（该目录为 `skill-manager` 管理的运行时副本）。

## 判定路径

- **新建技能**：确认归属（全局技能 / 项目技能）；用户未明说时先询问，再进入对应路径。
- **修改技能**：先查 `skill-manager --global list` 与当前项目 `.agents/skills/` 确认来源：
  - `repo` 为 `CNife/skills` → 走「全局技能」路径。
  - 位于当前项目 `.agents/skills/` → 走「项目技能」路径。
  - 第三方源（`repo` 非 `CNife/skills`）或来源不明 → 停止操作，向用户报告技能名与所属仓库，禁止直接修改 `~/.agents/skills/`。

## 路径 1：全局技能（`CNife/skills`）

1. **定位仓库**：依次检查 `~/workspace/skills` 与 `~/Personal/skills`；均不存在时停止，提示先克隆 `https://github.com/CNife/skills.git`。
2. **核实现场**：确认当前分支为 `main`（否则停下报告，不自动切分支），读取仓库 `AGENTS.md` 并保留已有无关改动。
3. **编辑与校验**：
   - 新建：按仓库规定的目录结构与规范创建技能文件，并同步更新仓库文档（如 `README.md`）。
   - 修改：编辑对应源码目录。
   - 运行仓库校验（`pre-commit run --all-files`，无 `pre-commit` 时运行 `python3 scripts/check_repo.py`）直至通过。
4. **提交推送**：仅暂存本次涉及的文件，一行中文提交信息提交并推送 `main`。
5. **同步到全局**：
   - 新建：
     ```bash
     skill-manager --global source update && \
     skill-manager --global enable CNife/skills <name> && \
     skill-manager --global sync
     ```
   - 修改：
     ```bash
     skill-manager --global source update && skill-manager --global sync
     ```
6. **完成标准**：`skill-manager --global list` 中 `<name>` 状态为 `linked`。

## 路径 2：项目技能

1. **确认落点**：确认当前项目 Git 根目录，路径固定为 `<repo-root>/.agents/skills/<name>/SKILL.md`。
2. **编辑与自检**：新建或修改技能文件，确保 frontmatter `name` 与目录名一致且 `description` 非空；若项目有技能检查脚本，一并运行通过。
3. **提交**：仅暂存 `.agents/skills/<name>/`，按当前项目 Git 规范（项目 `AGENTS.md` 或全局 Git 规则）提交。
