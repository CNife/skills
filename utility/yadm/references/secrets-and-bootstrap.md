# 机密文件、钩子与 Bootstrap

## Transcrypt 验证清单

默认只检查路径与属性，不读取或输出机密内容；仅当用户明确要求安全审计时才读取具体内容。

1. `(cd "$HOME" && yadm check-attr filter diff merge -- <path>)`：确认 `.gitattributes` 规则命中 `filter: crypt`。
2. `(cd "$HOME" && yadm gitconfig --get filter.crypt.required)`：确认仓库过滤器已启用。
3. `(cd "$HOME" && yadm transcrypt --list)`：对照实际加密受管范围（`.gitattributes` 仅声明过滤规则，未跟踪文件不会被加密）。

机密路径的 diff 会经 textconv 输出明文，默认仅看 `--stat`、`--name-status` 与属性状态。新增敏感文件入库前须先证明过滤器生效——明文一旦进入 Git 历史，事后补属性无法消除泄漏。

## 仓库钩子

- **`~/.config/yadm/githooks/pre-commit`**（经 `yadm gitconfig core.hooksPath "$HOME/.config/yadm/githooks"` 启用，兼容 macOS bash 3.2）：
  - 扫描暂存文件，按 `filter=crypt` 跳过加密文件、符号链接及工作区含未暂存改动的文件（打印 `yadm: 跳过有未暂存改动的文件` 并放行）。
  - 剥离 `##*` 变体后缀后，对 `.json`/`.jsonc`/`.yaml`/`.yml`/`.toml`/`.md`/`.lua`/`.js`/`.sh`/`.zsh`/`.zshrc`/`.zshenv` 调用 `dprint fmt --config ~/.config/yadm/dprint.json --stdin <logical>`；有变更时写回并 `git add`。
  - 最后调用 `${CRYPT_DIR}/transcrypt pre_commit` 校验加密文件。
- **`~/.config/yadm/hooks/post_rebase`**：rebase 或 cherry-pick 新引入的加密文件可能绕过 smudge 以密文（文件头 `U2Fs`）落盘，且 Git stat 缓存会让直接 `checkout` 跳过重写。该钩子会自动检测并对残留密文执行 `touch` + `yadm checkout --` 还原；疑似密文残留时可手动核对或重跑 `yadm bootstrap`。

## 新机 Bootstrap

仅在明确的新机初始化或环境修复任务中执行 `yadm bootstrap`；执行前先读取 `~/.config/yadm/bootstrap` 说明依赖与影响。

本仓 `~/.config/yadm/bootstrap`（可幂等重跑）会依次完成：

1. 配置 `core.excludesfile '~/.config/yadm/ignore'` 与 `core.hooksPath "$HOME/.config/yadm/githooks"`。
2. 检查 `dprint` 依赖，并用 `~/.config/yadm/dprint.json` 预热 7 类插件缓存（JSON/TOML/YAML/Markdown/JS/Shell/Lua）。
3. 检查 `transcrypt` 与 `openssl` 依赖；若过滤器或密码未就绪，在交互终端读取密码（仅存仓库外密码管理器，非 TTY 直接报错退出），以 `smudge → clean` 往返无损校验密码并在失败时清除本地错误密码。
4. 修复密文残留（文件头 `U2Fs`）并将全部加密文件权限设为 `600`。
5. 在 `omarchy` 发行版上补装 Fcitx5 Tokyo Night Storm 主题，最后提示新机为 `omp` `opencode-go` 凭据池执行两次 `/login`。
