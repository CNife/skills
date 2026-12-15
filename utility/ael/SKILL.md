---
name: ael
description: AEL 规格（.ael/）任务入口：理解系统与审 PR、写第一份规格、修订规格、按 contract 改代码时加载。
---

# AEL 工作流入口

四份工作流原文随 ael CLI 发布，各自带完整的边界、步骤与停止条件。按任务取一份，照它走：

| 任务 | 取 |
| --- | --- |
| 讲清系统、评估改动面、审 PR | `ael skill show understand` |
| `.ael/` 缺失或只有骨架，写第一份规格 | `ael skill show init` |
| 审计或修订已有规格 | `ael skill show edit` |
| 在既有 contract 下实现、修复、测试、重构 | `ael skill show code` |

在项目里跑 `ael setup` 时加 `--skills none`：四份工作流走全局 `ael` 派发器即可，项目内不再装重复的四个技能。

`ael skill` 不可用时先升级 ael CLI。任务换形时回到这里重选。
