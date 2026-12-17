---
name: handoff
description: 将当前会话压缩成临时交接文档写入系统临时目录，供新窗口接力继续。
disable-model-invocation: true
metadata:
  internal: true
---

# 跨窗口接力

把当前会话压缩成一份最小交接文档，让全新会话直接接着干。

## 产物与位置

写到系统临时目录：优先 `$TMPDIR`，无则 `/tmp`，Windows 用 `%TEMP%`，文件名 `<tmpdir>/handoff-<YYYYMMDD-HHMMSS>-<短横线主题>.md`（主题用短横线连接、不含 `/`）。成品落在仓库之外。有传入参数时，按参数指明的下个会话焦点裁剪内容。

## 固定四节

1. **下个会话焦点**：要解决的目标，以及可验收的终点。
2. **现状与产物指针**：只写已有文件、commit hash、分支、issue/PR 链接、具体行号；已有的 spec、计划、ADR、大段 diff 交给路径或 URL，读的人自己去看。
3. **已试路径与未决阻塞**：已排除的错路及原因、当前卡点、仍需拍板的问题。
4. **建议调用技能**：列出下一会话应加载或执行的技能名，如 `think`、`hunt`、`domain-modeling`、`codebase-design`、`check`、`no-mistakes`。

## 边界

- 密钥、token、密码与个人敏感信息一律替换为 `[REDACTED]`。
- 本技能只管未完任务的跨窗口接力：长期经验写 `nmem`，历史会话查 `obelisk`，长篇复盘留在原会话。

## 完成标准

文件在临时目录、四节齐全、只含指针不含大段粘贴、敏感信息已脱敏。回复给出文件绝对路径，外加一句建议新会话开场白。
