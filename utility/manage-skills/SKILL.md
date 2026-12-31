---
name: manage-skills
description: 创建、修改或安装 Agent 技能时调用：按归属分流到 CNife/skills 全局仓、项目 .agents/skills/ 或第三方源。
---

# 技能管理

编写或修改技能前先读 `writing-for-agents`。

`~/.agents/skills/` 由 `skill-manager` 以链接管理，禁止直接新建或修改其中文件；编辑一律回到源码目录。

## 判定路径

- 新建：不确定归属（全局 / 项目 / 第三方安装）时先问用户。
- 修改：查 `skill-manager --global list` 与当前项目 `.agents/skills/`：
  - `repo` 为 `CNife/skills` → 路径 1。
  - 项目目录内 → 路径 2。
  - 其他 → 路径 3。

## 路径 1：全局技能（`CNife/skills`）

1. 在 `~/workspace/skills` 操作；不存在则停止，提示克隆 `https://github.com/CNife/skills.git`。
2. 遵循仓库 `AGENTS.md`；不自动切分支，保留无关改动。
3. 编辑 `<category>/<name>/SKILL.md`；增删技能时同步 `README.md` 链接。
4. 运行 `pre-commit run --all-files`；未安装时运行 `python3 scripts/check_repo.py`，直至通过。
5. 只暂存本次文件，一行中文提交信息提交；`main` 上直接 `git push origin main`，隔离分支先确认 `git log origin/main..HEAD` 仅含本次提交并 `git fetch origin && git rebase origin/main`，再 `git push origin HEAD:main`。
6. 同步到全局：
   - 新建：`skill-manager source update && skill-manager --global enable CNife/skills <name>`
   - 修改：`skill-manager source update && skill-manager --global sync`
7. 完成标准：`skill-manager --global list` 中 `<name>` 为 `linked`。

## 路径 2：项目技能

1. 写入 `<repo-root>/.agents/skills/<name>/SKILL.md`。
2. frontmatter 的 `name` 与目录名一致、`description` 非空；项目有检查脚本时一并运行通过。
3. 确认未被 `.gitignore` 忽略；被忽略时按项目惯例显式跟踪或报告用户。
4. 只暂存 `.agents/skills/<name>/`，按项目 `AGENTS.md` 提交。

## 路径 3：第三方技能

- 安装：`skill-manager source add <owner/repo>`，用 `skill-manager source available-skills` 查技能名，再执行 `skill-manager --global enable <owner/repo> <name>`；完成标准同路径 1。
- 修改：停止改动并报告技能名与所属仓库，不修改缓存副本。
