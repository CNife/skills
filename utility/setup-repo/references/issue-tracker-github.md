# Issue 跟踪器：GitHub

本仓库的 issue 与规格存放在 GitHub Issues，统一用 `gh` 操作。

## 约定

- **创建**：`gh issue create --title "..." --body "..."`。多行正文用 heredoc。
- **查看**：`gh issue view <编号> --json number,title,body,labels,comments`。
- **列表**：`gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'`，按需加 `--label`、`--state`。
- **建子议题**：`gh issue create --parent <父编号> ...`，或事后再挂：`gh issue edit <父编号> --add-sub-issue <子编号>`（`gh` 2.94+）。旧版：`gh api --method POST repos/<owner>/<repo>/issues/<父编号>/sub_issues -F sub_issue_id=<子议题数据库 id>`，其中子议题数据库 id 取 `gh api repos/<owner>/<repo>/issues/<编号> --jq .id`，不是 `#编号`，也不是 `node_id`。仓库未启用子议题时，在子议题正文顶部写 `属于 #<父编号>`。
- **阻塞依赖**：用 GitHub 原生 issue 依赖，这是界面上可见的正规表示。加边：`gh issue create --blocked-by <n>,<n> ...` 或 `gh issue edit <子编号> --add-blocked-by <阻塞者编号>`（`gh` 2.94+）。旧版：`gh api --method POST repos/<owner>/<repo>/issues/<子编号>/dependencies/blocked_by -F issue_id=<阻塞者数据库 id>`，数据库 id 同样由 `gh api repos/<owner>/<repo>/issues/<编号> --jq .id` 取得。依赖功能不可用时，回退为子议题正文顶部的 `阻塞于： #<n>, #<n>`。所有阻塞者关闭，议题才算可开工。
- **统计未关闭的阻塞者**：`gh api repos/<owner>/<repo>/issues/<编号> --jq .issue_dependencies_summary.blocked_by`，返回 0 即可开工。`gh issue view <编号> --json blockedBy` 会带上已关闭的阻塞者，用 `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'` 过滤。
- **评论**：`gh issue comment <编号> --body "..."`。
- **加 / 去标签**：`gh issue edit <编号> --add-label "..."` / `--remove-label "..."`。
- **关闭**：先写说明 `gh issue comment <编号> --body "..."`，再 `gh issue close <编号>`。对已关闭的 issue 用 `gh issue close --comment` 会丢掉评论却仍返回 0，所以评论与关闭分开执行。

仓库由 `git remote -v` 推断，`gh` 在克隆目录内会自动识别。

## 防误发到他人仓库

只往用户自己的仓库建 issue。fork 里 `gh` 可能默认指向上游父仓库：每次会话的第一次 `gh issue create` 之前，先 `gh repo view --json nameWithOwner` 核对目标，不是本人仓库就向用户确认。

## PR 速查

- 读 PR：`gh pr view <编号>`；`gh pr view <编号> --comments`（非 TTY 时只打印评论，不含正文）；`gh pr diff <编号>` 看差异。
- 评论、加标签、关闭：`gh pr comment`、`gh pr edit --add-label`/`--remove-label`、`gh pr close`。

GitHub 的 issue 与 PR 共用一个编号空间，裸 `#42` 可能是任意一种：先用 `gh pr view 42` 解析，失败再回退到 `gh issue view 42`。

## 技能要求「发布到 issue 跟踪器」时

建一个 GitHub issue。

## 技能要求「取回相关工单」时

按上面的「查看」读取。
