# Issue 跟踪器：GitHub

本仓库的 issue 与规格存放在 GitHub Issues，用 `gh` 操作。

- 只往本人仓库建 issue：每次会话首次建 issue 前核对 `gh repo view`；fork 中 `gh` 可能默认指向上游，不符时向用户确认。
- 子议题与阻塞依赖用 GitHub 原生支持；旧版 `gh` 或功能不可用时，回退为子议题正文顶部标注。
- 先评论再关闭；对已关闭的 issue 用 `gh issue close --comment` 会丢掉评论却仍返回 0。
- issue 与 PR 共用编号空间：裸 `#N` 先按 PR 解析，失败再按 issue 解析。
- 技能要求「发布到 issue 跟踪器」时建 GitHub issue；要求「取回相关工单」时读取对应 issue。
