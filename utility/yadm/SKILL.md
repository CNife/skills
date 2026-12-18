---
name: yadm
description: 管理我的 yadm dotfiles：按个人约定处理仓库、alternates、transcrypt、bootstrap，并直接提交推送 main。
disable-model-invocation: true
---

# Yadm

以 `$HOME` 为工作树的 dotfiles Git 前端。

## 约定与安全红线

- 用户明确要求修改，即授权完成修改、验证、提交并直推 `main`（全局“远程仓库走 PR”规则的明确例外）；仅要求检查或解释时保持只读。
- 正常过程保持简洁，只报告结果；有风险、歧义或需决策时再解释。
- 禁止枚举完整仓库 Git 配置（`yadm gitconfig --list`、`--show-origin` 全量输出、`yadm enter` 里的 `git config -l`），以免输出 transcrypt 凭据；只查明确的非敏感单键。
- 本仓唯一加密方案是 transcrypt，不混用 `yadm encrypt`/git-crypt。默认不读取、不复述机密明文，机密路径仅看 `--stat` / `--name-status` 与属性状态；新增敏感文件入库前须先证明 `filter=crypt` 与 `filter.crypt.required` 均已生效。
- 以下高危操作超出普通修改授权，执行前必须单独说明影响并等待确认：
  - `yadm init -f`、`yadm clone -f`、`reset --hard`、覆盖工作树的 `checkout`/`restore` 或整树恢复
  - 移出追踪或删除受管文件（推送后其他机器 `pull` 会删除本地同名文件或中止）
  - 重设 transcrypt、切换加密体系、读取或输出机密内容
  - 未审阅的 `yadm bootstrap`、template 或 `alt-copy` 覆盖

## 常用命令与硬形状

- 所有 `yadm` 命令均以 `cd "$HOME"` 为工作目录，避免从子目录运行导致 pathspec 失配；用 `yadm <cmd>` 或 `yadm enter` 而非裸 `git`。仅在目录异常或需定位 `repo.git` 时查 `yadm introspect repo`。
- 摸清现场：`cd "$HOME" && yadm branch --show-current && yadm status --short`（默认隐藏未跟踪文件，不据此断言 `$HOME` 干净；查受管全集用 `yadm list -a`）。
- 已有无关改动属于用户现场，保留并避开；禁用 `yadm add .` / `yadm add -A`。
- `yadm help <subcmd>` 会忽略子命令只打总览；命令失败且现象反常时检查 `~/.config/yadm/hooks/` 与原始退出码，不加 `-f` 绕过报错。

## Alternates 核心规则

- 目标为指向 `##` 变体的符号链接时修改源变体，不改生成目标；改动变体后执行 `yadm alt`。
- 变体条件按“最宽泛且足够准确”选取：`##default` < `os` / `distro` / `distro_family` < `class` < `hostname`。
- 先复用现有属性与值，不把发行版名重复建模为 `class`；需要新增 `class`、组合条件或重划现有变体时先说明最小方案并询问。

## 注释例外

本仓受管配置文件允许保留两类注释，其余同义复述、过时注释或空兜底借口一律删除：

- **决策记录注释**：解释键名/值无法表达的非显然约束、取舍或外部限制（上游缺陷、平台/硬件行为、版本差异），附符号或文件指针；不为此沉淀 AEL 决策。
- **功能性注释**：shebang、PEP 723、`omarchy:` 元数据、lint 指令。

## 修改与交付

1. 确认当前分支为 `main`；否则报告现场，不自动切分支。
2. 编辑单一真源；新增文件先判定是否需要 alternate、transcrypt 或忽略规则。
3. 均在 `cd "$HOME"` 下用目标路径限定检查与暂存：`yadm diff --stat -- <paths>`、`yadm add -- <paths>`、`yadm diff --cached --stat -- <paths>`、`yadm diff --cached --name-status -- <paths>`（机密文件不看内容 diff）。
4. 运行能直接验证配置行为的检查或命令；无直接验证手段时明示限制。
5. 一行简短中文提交信息提交并推送：
   - 普通修改：`yadm commit -m "<msg>" -- <paths>`（`-m` 必须在 `--` 之前）
   - `yadm rm --cached` 移出追踪后：路径已不在索引，改用不带 pathspec 的 `yadm commit -m "<msg>"`（范围由第 3 步 `--cached` 核对保证）
   - 若提交报 0 条改动，先查 `yadm status --short`，勿重复原命令。
6. `yadm push origin main`；因远端分歧被拒时保留现场并报告，不自行 pull、rebase、reset 或强推。

## 按需查阅

- 新增/调整 alternates、组合条件、排查 `local.*` 或 `yadm config` / `gitconfig` 边界 → [references/alternates.md](references/alternates.md)
- 增删机密文件、验证 transcrypt、`post_rebase` 密文残留或新机 `yadm bootstrap` → [references/secrets-and-bootstrap.md](references/secrets-and-bootstrap.md)
- 移出追踪与 `~/.config/yadm/ignore`、`yadm pull` 冲突/未跟踪覆盖、或跨机核对 → [references/cross-machine-and-untrack.md](references/cross-machine-and-untrack.md)
