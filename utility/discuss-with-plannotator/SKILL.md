---
name: discuss-with-plannotator
description: 让 Agent 用 plannotator 与用户讨论问题、迭代方案直到通过。
disable-model-invocation: true
---

# 用 plannotator 讨论问题

`plannotator annotate` 会在浏览器中打开文档并阻塞等待用户提交批注或决策，适合逐轮审阅方案。

## 起草与打开

1. 把方案写入系统临时目录（`$TMPDIR` 或 `/tmp`），默认采用自包含 HTML（用 CSS 变量配合 `prefers-color-scheme` 适配亮/暗主题，不写死背景与文字色），除非用户另行指定格式。
2. 用 `plannotator annotate <文件路径> --gate --json` 启动（必须带 `--gate` 才会显示 Approve 按钮）。
3. 检测到本机有可用 Tailscale 网络时，设 `PLANNOTATOR_REMOTE=1 PLANNOTATOR_PORT=<空闲端口> PLANNOTATOR_URL_HOST=auto` 启动，并只把 Tailscale 直连地址发给用户（不要发终端同时印出的 `share.plannotator.ai` 链接，它没有回传通道）。不用 `--tailscale`：它依赖 `tailscale serve` 权限与严格的 WhoIs owner / allowlist 校验，在 tagged 设备上容易被拒或 403。

## 迭代与终止

- 收到 `annotated` 或带 `feedback` 的结果：按批注修改同一份方案文件并重新执行打开步骤；收到 `dismissed` 时向用户确认继续还是中止。
- **终止标准**：返回 `decision: "approved"` 且无评论（用户未留批注直接点 Approve），讨论结束。
