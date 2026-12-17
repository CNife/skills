---
name: how
description: 讲清子系统怎么工作：架构、运行流程、上手心智模型，以及放置与分层问题
disable-model-invocation: true
metadata:
  internal: true
---

# 怎么运转

探索代码库，回答「X 怎么工作」。范围含糊就先说明你的理解再探索，对方可以纠正。

## 1. 解释

发一个只读通用子代理，让它一次完成探索与写作：Cursor 用 `Task`（`subagent_type: generalPurpose`、`readonly: true`），Claude Code 用 `Agent`（`subagent_type: general-purpose`），OpenCode 用 `task`（`subagent_type: general`），Codex 用 `spawn_agent`。harness 没有子代理工具时（如未装扩展的 Pi），自己探索、自己写。

给它对方的问题和这段简报：

> 你在为资深工程师写一份架构说明。探索代码库，写出一份这样的说明：一个不熟悉这块的资深工程师读完能带走扎实的心智模型，并有足够信心开始在这里工作。你对代码库只有只读权限。

## 2. 呈现

把子代理的产出交给对方。为清晰或补对话上下文做轻编辑可以，不做大幅重写。

## 完成标准

说明覆盖四件事：这个子系统做什么、主要部件及它们的接缝、一次用户动作或请求的完整路径、改动前必须先知道的不变量。四件都能在正文里找到对应段落，说明才够用。
