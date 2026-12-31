# 跨平台渠道与卸载命令

## L2 `mise`

- 安装：`mise use -g <tool>`；指定后端用 `<backend>:<tool>`。后端顺位：官方 registry / `aqua:` → `github:<owner>/<repo>` / `gitlab:` / `forgejo:` / `http:` → `pypi:` / `npm:` / `go:` / `cargo:`。
- 失败回退：安装失败、shim 不可用，或包 postinstall/首次运行会改写 `bin` 时，先 `mise unuse -g <tool>` 并还原配置改动，再降级 L3。

## L3 独立语言工具链

仅用于 `mise` 无法承接的定制、Git 或插件场景：

- Python：`uv tool install`
- JS/TS：优先 `pnpm add -g` 或 `bun add -g`（独立全局目录，避开 `npm i -g` 随 `mise` Node 版本漂移），无两者再 `npm i -g`
- Go：`go install <module>@<rev>`
- Rust：`cargo install`（有 `cargo-binstall` 时优先）

## L4 预编译包与 L5 源码

- L4：单文件落 `~/.local/bin`；整包落 `~/.local/opt/<app>` 并软链到 `~/.local/bin`；桌面应用落盘见平台参考。
- L5：克隆并编译于 `~/.local/src/<app>`（保持 `~/github` 只读），产物落 `~/.local/bin` 或 `~/.local/opt/<app>`；官方安装脚本按审阅后的自建路径落盘。

## 卸载命令

- `mise`：删本体与配置用 `mise unuse -g <tool>`（仍有未清理版本补 `mise uninstall --all <tool>`）；仅删副本保留配置用 `mise uninstall --all <tool>`。
- 独立工具链：用各自卸载命令；Go 二进制先 `go version -m <bin>` 核实归属再移入回收站。
