# 领域文档

探索代码库时如何消费本仓库的领域文档。

## 探索前读这些

- 根目录的 `GLOSSARY.md`。
- 若根目录存在 `GLOSSARY-MAP.md`，改读它：它指向每个上下文的 `GLOSSARY.md`，按主题读取相关的那几份。
- 若仓库接入 AEL（存在 `.ael/`），组件边界、不变量与架构决策以 `.ael/` 为准：用 `ael map`、`ael contract <file>`、`ael inspect <id>`、`ael history <id>` 查阅；不再读取或创建 `docs/adr/`。

这些文件缺失时静默跳过：不报告缺失，也不提前建空文件。`domain-modeling` 会在术语真正定下来时按需创建词表；`.ael/` 由 `ael` 技能维护。

## 文件结构

单上下文（多数仓库）：

```text
/
├── GLOSSARY.md
└── src/
```

多上下文（根目录存在 `GLOSSARY-MAP.md`）：

```text
/
├── GLOSSARY-MAP.md
└── src/
    ├── ordering/
    │   └── GLOSSARY.md
    └── billing/
        └── GLOSSARY.md
```

## 沿用词表

输出里出现领域概念时（issue 标题、重构提案、假设、测试名），用 `GLOSSARY.md` 定义的那个词，不换成词表明确回避的同义词。

需要的概念不在词表里，是一个信号：要么在造项目不用的词（重新考虑），要么确实有缺口（记下来，交给 `domain-modeling`）。

## 显式声明决策冲突

输出与 `.ael/` 中已有 `Decision` 相矛盾时，明确指出来，而不是悄悄覆盖：

> 与 `Decision` `append_only_ledger` 冲突，但值得重新打开，因为……
