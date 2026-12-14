# 机密文件与 Bootstrap

## Transcrypt 验证清单

默认只检查路径与属性，不读取或输出机密内容；仅当用户明确要求安全审计时才读取具体内容。

1. `cd "$HOME" && yadm check-attr filter diff merge -- <path>`：确认 `.gitattributes` 规则命中 `filter: crypt`。
2. `yadm gitconfig --get filter.crypt.required`：确认仓库过滤器已启用。
3. `yadm transcrypt --list`：对照实际纳入范围；`.gitattributes` 声明不代表文件已受管或已加密。

机密路径的 diff 会经 textconv 输出明文，默认仅看 `--stat`、`--name-status` 和属性状态。新增敏感文件入库前须先证明过滤器生效——敏感文件一旦以明文进入 Git 历史，事后补属性无法消除泄漏。

## 新机 Bootstrap

仅在明确的新机初始化任务中执行 `yadm bootstrap`；执行前先读取 `~/.config/yadm/bootstrap` 说明其依赖和影响。

本仓 `~/.config/yadm/bootstrap`（可幂等重跑）会依次完成：

1. 检查 `transcrypt` 与 `openssl` 依赖；若过滤器或密码未就绪，在交互终端提示输入密码（密码仅存仓库外密码管理器，不写受管文件、提交、日志或答复；非 TTY 环境直接报错退出）。
2. 用 `smudge → clean` 往返无损校验密码；失败时自动清除本地错误密码。
3. 检测并修复以密文落盘（文件头 `U2Fs`）的加密文件，将全部加密文件权限设为 `600`。
4. 配置 `yadm gitconfig core.excludesfile '~/.config/yadm/ignore'`，并按 distro（如 `omarchy`）补装对应依赖主题。

## `post_rebase` 钩子

rebase 或 cherry-pick 新引入的加密文件可能绕过 smudge 以密文（`U2Fs`）落盘，且 Git stat 缓存会让直接 `checkout` 跳过重写。本仓 `~/.config/yadm/hooks/post_rebase` 会自动检测并对残留密文执行 `touch` + `yadm checkout --` 还原；遇到疑似密文残留时可手动核对或重跑 `yadm bootstrap`。
