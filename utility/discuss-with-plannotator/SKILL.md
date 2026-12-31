---
name: discuss-with-plannotator
description: 用 plannotator 逐轮批注并迭代方案直到通过（规划委托给 think 技能）。
disable-model-invocation: true
---

# 用 plannotator 讨论问题

批准前只改方案文档，不开始执行。

## 准备方案

方案用 `think` 技能定，写入 `$TMPDIR` 或 `/tmp`：

- **默认 Markdown**：原生渲染 Mermaid、`<details>`（块内避开字面量 `<details>` / `</details>` 防截断）与决策卡；仅用户指定或涉及 UI 布局、交互原型时改用自包含 HTML（CSS 变量配合 `prefers-color-scheme` 适配亮/暗主题）。
- **需用户拍板的取舍**写成 `:::question`（单选）、`:::question-multi`（多选）或 `:::question-text`（自由文本）块：

```markdown
:::question
问题标题

背景与影响面。

- [ ] 选项 A — 理由
- [ ] 选项 B — 理由

Recommended: 选项 A
:::
```

## 启动

后台运行 `<技能目录>/scripts/annotate.sh <文件路径>`（见 [annotate.sh](scripts/annotate.sh)）：脚本阻塞等待决定并打印访问链接，不自动打开浏览器。

聊天里只发脚本输出的 Tailscale 直连地址；忽略同印的 `share.plannotator.ai`（无回传通道），也不加 `--tailscale`（tagged 设备 403）。没有 Tailscale 时发脚本打印的地址。

## 迭代

- 收到 `annotated`：按批注与决策卡答案修改**同一份**方案文件（已决的 `:::question` 标 `- [x]` 或并入正文），回到「启动」。
- 收到 `dismissed`：向用户确认继续或中止。
- **完成标准**：返回 `decision: "approved"`，讨论结束（若附带 `feedback`，作为补充要求带入后续执行）。
