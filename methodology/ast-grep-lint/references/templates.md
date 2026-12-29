# ast-grep 规则库模板

模板经本机 `ast-grep 0.50.0` 的 `ast-grep test --skip-snapshot-tests` 与 `ast-grep scan` 正负用例实测。

`ast-grep test --skip-snapshot-tests` 校验每条规则的 `valid` / `invalid` 分类，免去快照文件维护。元规则需显式执行 `ast-grep scan .ast-grep/rules` 才会检查规则 YAML：`ast-grep scan` 的 `**` 通配不跨越 `.ast-grep` 隐藏路径段。ast-grep 单个规则文件只解析一份规则，因此两条元规则分文件存放。

## 1. 根目录 `sgconfig.yml`

```yaml
ruleDirs:
  - .ast-grep/rules
testConfigs:
  - testDir: .ast-grep/rule-tests
```

## 2. YAML 元规则与配对自测

### `.ast-grep/rules/message-requires-ref.yml`

```yaml
id: ast-grep-rule-message-requires-ref
language: YAML
files:
  - '**/*.yml'
  - '**/*.yaml'
message: "规则 message 必须标注出处：#<num> / commit hash / AEL:<id> / (baseline|bootstrap) (bootstrap)"
severity: error
rule:
  kind: block_mapping_pair
  all:
    - has:
        field: key
        regex: '^message$'
    - not:
        has:
          field: value
          regex: '(#\d+|\b[0-9a-f]{7,40}\b|\bAEL:[A-Za-z0-9_-]+\b|\b(?:baseline|bootstrap)\b)'
```

### `.ast-grep/rules/ignore-requires-reason.yml`

```yaml
id: ast-grep-ignore-requires-reason-comment
language: YAML
files:
  - '**/*.yml'
  - '**/*.yaml'
message: "ignores 条目必须附行内 # Reason: 注释 (bootstrap)"
severity: error
rule:
  all:
    - kind: block_sequence_item
      inside:
        kind: block_sequence
        inside:
          kind: block_node
          inside:
            kind: block_mapping_pair
            has:
              field: key
              regex: '^ignores$'
    - any:
        - inside:
            kind: block_sequence
            regex: '(?m)^\s*-\s+(?:[^#\n]|#[^ ]|# [^R]|# R[^e]|# Re[^a]|# Rea[^s]|# Reas[^o]|# Reaso[^n]|# Reason[^:])*$'
        - not:
            precedes:
              kind: comment
              regex: '^# Reason:'
```

### `.ast-grep/rule-tests/meta-rules-test.yml`

```yaml
id: ast-grep-rule-message-requires-ref
valid:
  - |
    message: "禁止 core 层向上依赖 (#123)"
  - |
    message: "禁止使用 any 逃生门 (a1b2c3d)"
  - |
    message: "遵循 AEL:core-boundary 约束"
  - |
    message: "建库初始规则 (baseline)"
  - |
    message: "元规则自身自检 (bootstrap)"
invalid:
  - |
    message: "禁止 core 层向上依赖"
  - |
    message: "请遵守分层约束，详见文档"
---
id: ast-grep-ignore-requires-reason-comment
valid:
  - |
    ignores:
      - "src/legacy/a.ts" # Reason: legacy baseline, cleanup #200
invalid:
  - |
    ignores:
      - "src/legacy/a.ts"
  - |
    ignores:
      - "src/legacy/a.ts" # TODO: 待清理
  - |
    ignores:
      - "src/legacy/a.ts"
      # Reason: legacy baseline
  - |
    ignores:
      - "src/legacy/a.ts" # Reason: first
      - "src/legacy/b.ts"
  - |
    ignores:
      - "src/#legacy.ts"
      # Reason: legacy baseline
```

## 3. 业务规则与配对测试示例

### `.ast-grep/rules/core-no-upward-import.yml`

```yaml
id: core-no-upward-import
language: TypeScript
files:
  - src/core/**/*.ts
ignores:
  - src/core/legacy/adapter.ts # Reason: legacy baseline, cleanup #200
message: "core 层禁止引用上层模块；将共享契约下沉到 core 或改为依赖倒置 (#123)"
severity: error
rule:
  any:
    - kind: import_statement
      has:
        field: source
        regex: '["'']@?/?(src/)?(\.\./)*(features|app|ui|pages)/'
    - kind: export_statement
      has:
        field: source
        regex: '["'']@?/?(src/)?(\.\./)*(features|app|ui|pages)/'
```

### `.ast-grep/rule-tests/core-no-upward-import-test.yml`

```yaml
id: core-no-upward-import
valid:
  - "import { Entity } from '../core/entity'"
  - "import type { Port } from '@/core/ports'"
  - "export { Entity } from './entity'"
  - |
    import {
      Entity,
      Port,
    } from '@/core/model'
invalid:
  - "import { OrderService } from '@/features/order/service'"
  - |
    import {
      OrderService,
    } from '../../features/order/service'
  - "export * from '@/app/bootstrap'"
  - "export { useCart } from '@/ui/hooks'"
  - "import '@/pages/dashboard'"
```

## 4. `AGENTS.md` 最小指针

```markdown
- 架构与结构边界规则位于 `.ast-grep/rules/`（测试在 `.ast-grep/rule-tests/`），通过 `ast-grep scan` 与 `ast-grep test` 校验；`refactor`、`fix` 或评审中发现可机械判定的边界问题时在同一变更补规则与测试，合理例外集中在规则 YAML 的 `ignores:` 并写明 `# Reason:`。
```
