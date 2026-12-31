---
name: yadm
description: 管理我的 yadm dotfiles：按个人约定处理仓库、alternates、transcrypt、bootstrap，并直接提交推送 main。
disable-model-invocation: true
---

# Yadm

以 `$HOME` 为工作树的 dotfiles Git 前端。

## 约定与安全红线

- 明确要求修改即授权编辑、验证、提交并直推 `main`（免走 PR）；仅检查或解释时只读。
- 正常只报告结果；有风险、歧义或需决策再解释。
- 仅查非敏感单键（`yadm gitconfig --get <key>`）；禁止枚举完整仓库配置（`gitconfig --list`、`--show-origin`、`yadm enter` 或裸 `git` 的 `config -l`/`--list`），防泄露 transcrypt 凭据。
- 唯一加密方案为 transcrypt，禁用 `yadm encrypt`/git-crypt。机密路径不读不复述明文，仅看 `--stat`/`--name-status` 与属性；新增敏感文件入库前须先证实 `filter=crypt` 与 `filter.crypt.required` 生效。
- 以下高危操作先说明影响并等确认：
  - `init -f`、`clone -f`、`reset --hard`、覆盖工作树的 `checkout`/`restore` 或整树恢复
  - 移出追踪或删除受管文件（推送后他机 `pull` 会删本地同名文件或中止）
  - 重设/切换加密体系、读取或输出机密内容
  - 未审阅的 `yadm bootstrap`、template 或 `alt-copy` 覆盖

## 常用命令与硬形状

- 全命令用子壳 `(cd "$HOME" && yadm <cmd>)`；常规 Git 子命令（`log`/`show`/`ls-files`/`rev-parse`/`bundle` 等）直走 `yadm`，免用裸 `git --git-dir=...`（排错再查 `yadm introspect repo`）。
- 现场：`(cd "$HOME" && yadm branch --show-current && yadm status --short)`（默认 `-uno`，禁对整棵 `$HOME` 传 `-uall`/`--untracked-files=all`）；受管全集 `yadm list -a`。
- 配置键：Git 键（`core.*`、`remote.*`、`filter.*`、`credential.*`、`pull.*`）用 `yadm gitconfig --get <key>`；`yadm.*` 与 `local.*` 用 `yadm config`。
- 避开用户已有无关改动；禁用 `yadm add .` / `-A`。
- `yadm help <subcmd>` 只打总览；失败或反常时查 `~/.config/yadm/{githooks,hooks}/` 与原始退出码，不加 `-f` 绕过。

## Alternates 核心规则

- 目标为指向 `##` 变体的符号链接时修改源变体，随后执行 `yadm alt`。
- 条件取最宽泛且足够准确：`##default` < `os` / `distro` / `distro_family` < `class` < `hostname`；复用现有属性，勿把发行版名建为 `class`；新增 `class`、组合条件或重划变体前先给最小方案并询问。

## 注释例外

受管配置仅保留两类注释，其余同义复述、过时说明或空借口一律删除：

- **决策记录**：解释键值无法表达的约束、取舍或外部限制（上游缺陷、平台/硬件行为、版本差异），附符号或文件指针；不为此写 AEL 决策。
- **功能性**：shebang、PEP 723、`omarchy:` 元数据、lint 指令。

## 修改与交付

1. 确认分支为 `main`；否则报告现场，不自动切分支。
2. 编辑单一真源；新文件先判是否需 alternate 或 transcrypt。
3. `(cd "$HOME" && ...)` 限定路径检查与暂存：`yadm diff --stat -- <paths>`、`yadm add -- <paths>`（移出追踪用 `yadm rm --cached -- <paths>`）、`yadm diff --cached --name-status`（核对无无关暂存）、`yadm diff --cached --stat -- <paths>`（机密不看内容 diff）。
4. 运行能直接验证配置行为的检查；无直接手段时明示限制。
5. 一行中文提交（`githooks/pre-commit` 用 `dprint` 格式化非加密暂存并跳过含未暂存改动文件，再跑 `transcrypt pre_commit`）：
   - 暂存区仅含目标路径（含 `rm --cached`）：直接 `yadm commit -m "<msg>"`，避免 pathspec 提交叠加 `dprint` 重排致索引滞后。
   - 已有无关暂存：`yadm commit -m "<msg>" -- <paths>`（`-m` 在 `--` 前）；若 `dprint` 重排致主索引滞后于 `HEAD`（`status` 现 `MM`），补跑 `yadm add -- <paths>` 并核对 `yadm diff HEAD --stat -- <paths>` 为空（非空则补提交）。
   - 报 0 条改动时先查 `yadm status --short`，勿重复原命令。
6. `yadm push origin main`；远端分歧被拒时保留现场并报告，不自行 pull、rebase、reset 或强推。

## 按需查阅

- alternates 细则、模板覆盖或 `local.*` 存储路由 → [references/alternates.md](references/alternates.md)
- 机密验证、`pre-commit`/`post_rebase` 钩子或新机 bootstrap → [references/secrets-and-bootstrap.md](references/secrets-and-bootstrap.md)
- 移出追踪（含 `##` 变体解绑）、`pull` 冲突或跨机同步（含 MacBook bundle） → [references/cross-machine-and-untrack.md](references/cross-machine-and-untrack.md)
