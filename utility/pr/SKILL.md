---
name: pr
description: "撰写 PR 正文时使用。"
---

使用以下模板撰写 PR 正文：

```markdown
## 摘要

<图表、diff 草案或树状结构>

## 证据

- **修改前：**<截图/输出/失败的测试运行结果>
  **修改后：**<截图/输出/通过的测试运行结果>

## 合并风险

**门类型：**<单向门或双向门>

<可选：说明>

**影响范围：**<单个词概括>

<可选：合并后可能引发的连锁影响>
```

## 各节说明

略过开场白，保持行文简短；使用 `GLOSSARY.md` 中的领域术语。

### 摘要

选择能够说清核心要点的最小视图。

- 用伪代码展示逻辑或算法：

```text
on(save)
  if 内容未变化
    return 缓存结果
  写入新内容
  return 最新结果
```

- 用调用树展示运行时控制流：

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- 用组件树展示 UI 结构，包含关键的状态与模块边界：

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- 用浅层文件树展示文件职责或大范围重构：

```text
src/
├── commands/       # 解析用户操作
├── sessions/       # 管理会话状态
└── transport/      # 发送 API 请求
```

- 用 Mermaid 展示组件交互、控制流或数据流：

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: 选择命令
    UI->>Daemon: 发送展开后的提示词
    Daemon-->>UI: 流式返回结果
```

- 当重点在于变更内容且外围结构已存在时，使用 `diff`，并让 diff 形状与主题匹配。

组件变更：

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

文件布局变更：

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # 展开斜杠命令
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

调用树或调用栈变更：

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

状态或控制流变更：

```diff
 on(save)
-  写入内容
+  if 内容未变化
+    return 缓存结果
+  写入新内容
+  使缓存失效
```

- 当大部分内容都是新增、省略上下文会隐藏归属关系或执行顺序，或读者需要可复制的目标形态时，展示完整代码块：

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

#### 编写指引

把每张可视化视图紧邻其支撑的简短文字放置。仅保留解答当前问题或推进当前讨论选项所需的调用、文件、props、状态与边界。

按需选用其中一种或几种，通常不会全部使用；自行判断，避免信息过载。

### 证据

提供改动确实有效的具体证据，并展示修改前后的对比。

当环境支持且改动涉及视觉效果时，截图属于 S 级证据。

基于执行的证据属于 A 级证据，例如测试结果和控制台输出。使用伪代码展示原本失败、如今通过的具体测试。

### 合并风险

说明本次改动属于单向门还是双向门。双向门可以退回，单向门不可逆。回滚成本低的 PR 风险更低；涉及破坏性操作或难以撤销决策的改动属于单向门。

影响范围（blast radius）指本 PR 引入改动可能波及的范围与后果。应考虑所有可能性，例如布局偏移、破坏下游调用方兼容性、移动端响应异常等。
