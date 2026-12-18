---
name: discuss-with-plannotator
description: 用 plannotator 逐轮批注并迭代方案直到通过（规划委托给 think 技能）。
disable-model-invocation: true
---

# 用 plannotator 讨论问题

用 `plannotator annotate` 在浏览器打开方案并等待批注与决策，逐轮修改直到通过。

## 准备方案

方案怎么定委托给 `think` 技能（需要定方案或做取舍时先走 `/think`），再将文档写入 `$TMPDIR` 或 `/tmp`：

- **默认 Markdown**：原生渲染 Mermaid、`<details>`（块内避开字面量 `<details>` / `</details>` 防截断）与决策卡；仅用户指定或涉及 UI 布局、交互原型时改用自包含 HTML（CSS 变量配合 `prefers-color-scheme` 适配亮/暗主题）。
- **需用户拍板的取舍**写成 `:::question`（单选）、`:::question-multi`（多选）或 `:::question-text`（自由文本）块：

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

1. 执行 `plannotator annotate <文件路径> --gate --json`（必须带 `--gate` 才显示 Approve 按钮），并按运行环境附加环境变量：
   - **位于 Tern 中**（`[ -n "${TERN_PANE:-}" ] && command -v tern >/dev/null`）：设 `PLANNOTATOR_PRESENTER=<技能目录>/scripts/tern-presenter.py`（见 [tern-presenter.py](scripts/tern-presenter.py)），直接在当前标签页新建并最大化浏览器窗格展示且跳过系统浏览器，批注或通过后自动关闭窗格并回到原终端（呈现器异常时自动回退系统浏览器）。
   - **非 Tern 环境**：不设 `PLANNOTATOR_PRESENTER`，沿用 `plannotator` 默认行为打开系统浏览器。
   - **本机有可用 Tailscale 网络时**（远程 Tern 下亦必需）：附加 `PLANNOTATOR_REMOTE=1 PLANNOTATOR_PORT=<空闲端口> PLANNOTATOR_URL_HOST=auto`，**只发 Tailscale 直连地址**（忽略终端同印的 `share.plannotator.ai`，它无回传通道；不用 `--tailscale`，它依赖 `tailscale serve` 权限与 WhoIs owner 校验，在 tagged 设备上易 403）。

## 迭代

- 收到 `annotated`：按批注与决策卡答案修改**同一份**方案文件（已决的 `:::question` 标 `- [x]` 或并入正文），回到「打开」。
- 收到 `dismissed`：向用户确认继续或中止。
- **完成标准**：返回 `decision: "approved"`，讨论结束（若附带 `feedback`，作为补充要求带入后续执行）。
