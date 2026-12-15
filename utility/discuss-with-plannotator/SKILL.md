---
name: discuss-with-plannotator
description: 用 plannotator 起草、批注并逐轮迭代方案直到通过。
disable-model-invocation: true
---

# 用 plannotator 讨论问题

用 `plannotator annotate` 在浏览器打开方案并等待批注与决策，逐轮修改直到通过。

## 起草

把方案写入 `$TMPDIR` 或 `/tmp`。默认采用 **Markdown**（原生渲染 Mermaid、`<details>` 与 `:::question`）；仅用户指定或涉及 UI 布局、交互原型时采用自包含 HTML（CSS 变量配合 `prefers-color-scheme` 适配亮/暗主题）。

每份方案落位以下五点：

- **开篇定界**：开头 2–3 句交代要解决的问题、目标产出、非目标与依赖前提，文档脱离对话历史也能独立读懂。
- **单一推荐与脆弱假设**：直接给一个推荐方案及理由，写明最脆弱假设（「假设 X；若不成立，会 Y」）及推翻条件；仅存在实质取舍时附一个备选，必要时附最小可行路径。
- **篇幅向核心倾斜**：顺着内容自身的因果逻辑展开；通过删减无关支线保持精炼，把篇幅留给核心机制与关键权衡，用平实语言把关键点写实（无 TBD/待定占位）。
- **结构承载关系**：流程、架构与状态用 Mermaid，对比与映射用表格，核心结论用 `> [!IMPORTANT]`，长代码与补充论证收进 `<details>`（块内避开字面量 `<details>` / `</details>`，否则 Plannotator 会截断或提前闭合）。
- **分歧上决策卡**：需用户拍板或存在前提冲突的取舍，写成 `:::question`（单选）、`:::question-multi`（多选）或 `:::question-text`（自由文本）块：

```markdown
:::question
问题标题

一两句背景与影响面。

- [ ] 选项 A — 理由
- [ ] 选项 B — 理由

Recommended: 选项 A
:::
```

## 打开

1. 执行 `plannotator annotate <文件路径> --gate --json`（必须带 `--gate` 才显示 Approve 按钮）。
2. 本机有可用 Tailscale 网络时，设 `PLANNOTATOR_REMOTE=1 PLANNOTATOR_PORT=<空闲端口> PLANNOTATOR_URL_HOST=auto` 启动，**只发 Tailscale 直连地址**（忽略终端同印的 `share.plannotator.ai`，它无回传通道；不用 `--tailscale`，它依赖 `tailscale serve` 权限与 WhoIs owner 校验，在 tagged 设备上易 403）。

## 迭代

- 收到 `annotated`：按批注与决策卡答案修改**同一份**方案文件（已决的 `:::question` 标 `- [x]` 或并入正文），回到「打开」。
- 收到 `dismissed`：向用户确认继续或中止。
- **完成标准**：返回 `decision: "approved"`，讨论结束（若附带 `feedback`，作为补充要求带入后续执行）。
