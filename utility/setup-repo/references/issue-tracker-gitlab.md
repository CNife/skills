# Issue 跟踪器：GitLab

本仓库的 issue 与规格存放在 GitLab Issues，统一用 [`glab`](https://gitlab.com/gitlab-org/cli) 操作。

## 约定

- **创建**：`glab issue create --title "..." --description "..."`。多行描述用 heredoc；`--description -` 打开编辑器。
- **查看**：`glab issue view <编号> --comments`；机器可读输出加 `-F json`。
- **列表**：`glab issue list -O json`，按需加 `--label` 过滤。
- **评论**：`glab issue note <编号> --message "..."`。GitLab 把评论叫 note。
- **加 / 去标签**：`glab issue update <编号> --label "..."` / `--unlabel "..."`，多个标签可用逗号分隔或重复该参数。
- **关闭**：`glab issue close <编号>` 不接受关闭评论，所以先用 `glab issue note <编号> --message "..."` 写说明，再 `close`。
- **关联 issue**：`glab issue create --linked-issues <编号> --link-type relates_to`，或在 issue 页面用 `relates_to` 关联。
- **阻塞依赖**：用 `/blocked_by #<编号>` 快捷动作，以 note 形式发出：`glab issue note <子编号> --message "/blocked_by #<阻塞者编号>"`。原生阻塞链接属于 Premium/Ultimate 功能；免费层或不可用时，回退为描述顶部的 `阻塞于： #<n>, #<n>`。所有阻塞者关闭，议题才算可开工。
- **合并请求**：GitLab 把 PR 叫 merge request，命令形状与 `gh pr ...` 一致，把 `pr` 换成 `mr`，把 `comment`/`--body` 换成 `note`/`--message`：`glab mr create`、`glab mr view`、`glab mr note`、`glab mr update --label`/`--unlabel`、`glab mr close`。

仓库由 `git remote -v` 推断，`glab` 在克隆目录内会自动识别。

与 GitHub 不同，GitLab 的 issue 与 MR 各自独立编号，`#42` 在确认了是哪一种表面之后不会有歧义。

## 技能要求「发布到 issue 跟踪器」时

建一个 GitLab issue。

## 技能要求「取回相关工单」时

执行 `glab issue view <编号> --comments`。
