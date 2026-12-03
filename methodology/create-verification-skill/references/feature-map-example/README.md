# Notes 验证地图

本目录是 Notes 用户可见行为的维护真源。驱动前先读索引，再按对应功能文件当配方用。

## 基线前置

- 用一次性数据目录在 `http://127.0.0.1:4173` 启动 Notes。
- 设 `NOTES_DATA_DIR=/tmp/notes-verify-$RUN_ID`，并发运行不共享状态。
- 种下标题为 `Quarterly plan` 和 `Grocery list` 的笔记。
- 把 `control-notes` 和 `notes` CLI 放进 `PATH`。
- 运行 `control-notes doctor`，要求 URL、数据目录和构建版本都符合预期。
- 不驱动不是本次验证运行启动的实例。

## 驱动约定

- 每条配方从基线状态开始，除非它的前置另有说明。
- 优先用 ARIA 角色和可访问名称，不用 CSS selector 或 DOM 位置。
- 命令按字面执行，引号和 flag 不改写。
- 浏览器动作走 `control-notes browser`。
- 终端动作走 `control-notes cli -- <command>`。
- 变更之后恢复种子数据。清理时不移除证据产物。

## 取证与跳过上报

- 抓用户动作和结果状态，不只看最终屏。
- UI 证据含 ARIA 快照，以及带应用标识的截图。
- CLI 证据含命令、stdout、stderr、退出码。
- 变更证据含存储值的第二视角只读确认。
- 每份产物记录功能 ID 和所用入口。
- 达不到的路径上报尝试过的命令与未满足的前置。
- 不得把经由别的路径验证过的入口报成已验证。

## 功能文件契约

每个功能文件以 H1 标题开头，接一段描述用户可见行为的文字，然后严格按顺序使用四个 H2。

1. `Sub-features`：短 ID 加一行行为说明。
2. `How to get to it (user POV)`：列出每个用户入口。
3. `Driving it with <harness>`：以 `Preconditions:` 开头，用带标签的 bullet 把每个用户动作与确切命令、可观察结果配对。
4. `Gotchas`：会浪费或作废一次验证的陷阱。

地图里不写实现细节，只写用户路径、稳定把手、必需状态、命令和可观察证据。

## 功能

- [Create a note](./create-note.md) 覆盖浏览器与 CLI 创建、取消、持久化和清理。
- [Search notes](./search.md) 覆盖工具栏、键盘和 CLI 搜索，以及命中、空结果和清空状态。
