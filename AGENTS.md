# 本仓库

个人 AI agent 技能集合。目录和可用技能见 README.md。

## 修改技能

所有编辑落在 `<category>/<name>/` 仓库源码；`~/.agents/skills/<name>/` 仅是运行时副本。

1. 用 `fd <name>` 定位源码。
2. 修改并验证：脚本在技能目录运行 `uv run --script scripts/<file>.py`；提交前 `pre-commit run --all-files`。改 Python 脚本前读 `docs/agents/python-scripts.md`（PEP 723 约定、Python 底线、shebang 规范）。
3. 推送到 main 后，运行 `skill-manager --global source update && skill-manager --global sync` 同步安装副本（GitHub 仓库为唯一源）。
4. 完成前确认 `name:` 与目录名一致、`description:` 完整；目录结构变动时更新 README.md。

## 存档技能

不再维护的技能移入 `.archive/<name>/`，并在 `SKILL.md` frontmatter 加 `metadata.internal: true`。重新安装存档技能用 `skill-manager --global enable --all CNife/skills <name>`。

## 本地钩子

`.githooks/post-merge` 在合并或快进拉取完成后，删除已合并到默认分支的本地分支：删除前向上游远程确认该分支确已消失，合并判定为祖先关系成立，或以 `git merge-tree` 模拟合并到默认分支后结果与默认分支完全相同（覆盖 squash 合并）；默认分支无法确定时不删除。远程分支本身由 GitHub 仓库设置 `delete_branch_on_merge` 在合并时删除，该设置只存在于服务端、不在仓库文件中。新克隆安装钩子：`ln -sf ../../.githooks/post-merge .git/hooks/post-merge`。

## 按需参考

- 改 Python 脚本（`scripts/*.py`）时，读 `docs/agents/python-scripts.md`。
- 创建、读取或管理 GitHub issue 与 PR 时，读 `docs/agents/issue-tracker.md`。
- 使用 `domain-modeling`、`GLOSSARY.md` 或 `docs/adr/` 时，读 `docs/agents/domain.md`。
