# 本仓库

个人 AI agent 技能集合。目录和可用技能见 README.md。

## 工作流（Push to Main）

本仓库为单人维护的技能库，采用 **Push-to-Main** 工作流，直接提交并推送 `main`（不走功能分支与 PR，此约定优先于全局的“有远程仓库走分支 + PR”默认规则）。

## 修改技能

所有编辑落在 `<category>/<name>/` 仓库源码；`~/.agents/skills/<name>/` 仅是运行时副本。

1. 写或改技能前，先读 `writing-for-agents` 技能。
2. 改动较大的技能重构或核心机制调整，在 `git push origin main` 前用独立 Subagent 执行 `/check` 审查未推送的提交（`git diff origin/main..HEAD`）；常规小修小补可直接推送。
3. 推送到 `main` 后，运行 `skill-manager --global source update && skill-manager --global sync` 同步安装副本（GitHub 仓库为唯一源）。

## 存档技能

不再维护的技能移入 `.archive/<name>/`。

## 按需参考

- 创建、读取或管理 GitHub issue 时，读 `docs/agents/issue-tracker.md`。
- 使用 `domain-modeling`、`GLOSSARY.md` 或 AEL（`.ael/`）时，读 `docs/agents/domain.md`。
