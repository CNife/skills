---
name: ast-grep-lint
description: 用 ast-grep 建立单文件结构边界规则库、元规则自检与基线棘轮，并接入分级门禁
disable-model-invocation: true
---

# ast-grep 结构守卫

把单文件语法树可确定性判定的结构边界写成规则：每条规则带出处与配对测试，存量违规进基线并逐次收缩，例外集中在规则配置中。

## 适用边界

- 纳入：分层与模块导入边界、逃生门与脆弱写法、项目专属高频误区，且能由单文件语法树确定性判定。
- 转交：架构消除与类型约束交由 `correct`；编译器、包拆分与跨文件依赖图交由相应构建工具；组件边界、不变量与非显然架构决策记录在 `.ael/` 单一真源。
- 例外落点：合理例外集中在规则 YAML 的 `ignores:` 并附 `# Reason:`、到期条件与批准人；第一方源码保持无忽略注释。

## 模式判定

检查根目录 `sgconfig.yml`：不存在走路径 A（首次初始化），已存在走路径 B（日常演进）。

## 路径 A：首次初始化

按需读取 `references/templates.md` 获取模板与实测命令，按序执行。

1. **探测与定界**：确认语言、目录分层、`AGENTS.md`、`.ael/`、既有 `check-fast` / `check-full` / CI 与本机 `ast-grep --version`。完成标准：列出可机械判定的边界候选及其出处真源（issue、commit 或 `.ael/` 决策）。
2. **建立骨架与元规则**：按模板落地根目录 `sgconfig.yml`、`.ast-grep/rules/`、`.ast-grep/rule-tests/`，写入两条 YAML 元规则及配对自测；实测 `message:` 无出处与 `ignores:` 无 `# Reason:` 的负向用例被分别拦截，移除违规后恢复。完成标准：`ast-grep test --skip-snapshot-tests` 与 `ast-grep scan .ast-grep/rules` 全绿。
3. **挖掘初始规则与冻结基线**：按通用分层、语言防绕过、项目专属三层逐条落地规则与配对 `valid` / `invalid` 测试，覆盖多行、分组、重导出与别名变体；每条 `message:` 标注 `#<num>`、7–40 位 commit hash 或 `AEL:<id>`，建库初始允许 `baseline` / `bootstrap`。存量少则最小化修复，存量多则收入对应规则 `ignores:` 并注 `# Reason: legacy baseline, ...`。完成标准：每条规则有出处与通过的正负用例，`ast-grep scan` 在真实代码上全绿。
4. **接入分级门禁**：`check-fast` / `pre-commit` 跑 `ast-grep scan`；`check-full` 与 CI 确定性门禁同时跑 `ast-grep scan` 与 `ast-grep test --skip-snapshot-tests`。元规则自检需额外跑 `ast-grep scan .ast-grep/rules`，以覆盖隐藏规则目录内的 YAML。涉及敏感 CI workflow 须先获授权，未授权则在汇报中给出接入片段。完成标准：本地实跑上述命令退出码为 0，注入真实违规时门禁变红。
5. **写入 `AGENTS.md` 最小指针**：按模板写明规则与测试目录、运行命令与棘轮维护约定，不复述规则明细。完成标准：`AGENTS.md` 仅新增一行指针，无规则清单。
6. **汇报**：列出新增规则与出处、修复或冻结基线清单、门禁接入位置与实测输出（含负向用例拦截结果）。

## 路径 B：演进（加规则 / 缩基线）

- **新增或收紧规则**：确认问题无法在架构或类型层消除 → 按模板写带出处的规则与变体 `valid` / `invalid` 测试 → 存量多时先收入 `ignores:` 冻结基线 → 实测真实违规变红、修复或基线生效后变绿。
- **收缩基线或修订规则**：删去已清理的 `ignores:` 条目及 `# Reason:` 注释，或收窄/删除高频误报规则 → 实测 `ast-grep test --skip-snapshot-tests`、`ast-grep scan` 与 `ast-grep scan .ast-grep/rules` 全绿。
