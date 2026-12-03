# 领域文档

探索代码库时如何消费本仓库的领域文档。

## 探索前读这些

- 根目录的 `GLOSSARY.md`。
- 若根目录存在 `GLOSSARY-MAP.md`，改读它：它指向每个上下文的 `GLOSSARY.md`，按主题读取相关的那几份。
- `docs/adr/` 中与即将改动的区域相关的 ADR；多上下文仓库还要看 `src/<上下文>/docs/adr/` 里的上下文级决定。

这些文件缺失时静默跳过：不报告缺失，也不提前建空文件。`domain-modeling` 技能会在术语或决定真正定下来时按需创建它们。

## 文件结构

单上下文（多数仓库）：

```text
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

多上下文（根目录存在 `GLOSSARY-MAP.md`）：

```text
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← 系统级决定
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← 上下文级决定
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## 沿用词表

输出里出现领域概念时（issue 标题、重构提案、假设、测试名），用 `GLOSSARY.md` 定义的那个词，不换成词表明确回避的同义词。

需要的概念不在词表里，是一个信号：要么在造项目不用的词（重新考虑），要么确实有缺口（记下来，交给 `domain-modeling`）。

## 显式声明 ADR 冲突

输出与已有 ADR 相矛盾时，明确指出来，而不是悄悄覆盖：

> 与 ADR-0007（事件溯源订单）冲突，但值得重新打开，因为……
