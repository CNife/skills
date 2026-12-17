---
name: setup-repo
description: 定义适合 agent 开发的规范仓库状态（AGENTS.md、领域文档、CI/lint/pre-commit），并在空仓新建或旧仓校准时向该状态收敛。
disable-model-invocation: true
---

# 仓库搭建

定义适合 agent 开发的规范仓库状态；无论面对空白目录还是已有仓库，都探测现状与规范的差距，推动仓库向规范收敛。

## 规范状态

1. **基础骨架**：Git 仓库（默认 `main`）、`README.md`（定位与一句话用途）、`.gitignore`（OS/编辑器产物、`.env`、构建缓存与密钥），明确需求时配 `LICENSE`。
2. **工程门禁（CI / lint / pre-commit）**：根据当前技术栈与远端条件决定；已定语言或已有代码时，补齐匹配技术栈的 lint/格式化、`pre-commit` 本地钩子与 CI 检查；空仓且技术栈未定时暂不硬塞。
3. **唯一入口指引（`AGENTS.md`）**：仅维护根目录 `AGENTS.md`（旧仓若存在 `CLAUDE.md` 则在确认后迁入 `AGENTS.md`），保持精简——只写工作区特有约定、验证命令与按需指针（长规范外提至 `docs/agents/<topic>.md`）。最小参考骨架：

```markdown
# <项目名>

<一句话用途与技术栈。>

## 工作区

- <构建、测试、lint 与 pre-commit 约定>

## 按需参考

- 术语与架构决策遵循 `domain-modeling`（`GLOSSARY[-MAP].md`、`docs/adr/`）。
```

4. **领域与决策资产**：加载 `domain-modeling` 技能对齐 `GLOSSARY[-MAP].md` 与 `docs/adr/`——以懒创建为主，不预建空壳；已有明确术语或核心决策时当场落盘。

## 向规范收敛

- **目录不存在或为空**：一次问清缺失的目标（缺目录名按目标生成 kebab-case）、位置（接受 `~/...`）、技术栈（如已知）与 `LICENSE`，建目录并 `git init -b main` 后按规范搭建。
- **已有文件但无 `.git`**：先确认是另换空路径新建，还是原地 `git init -b main` 纳管（不覆盖已有文件），纳管后按「已有 `.git`」收敛。
- **已有 `.git`**：探测现存文件、技术栈与远端配置，对照「规范状态」列出差距与拟补方案，确认后就地补全（更新 `AGENTS.md` 时保留原有非冲突内容）。

新建仓库可直接提交（完成时工作区干净且位于 `main`）；已有仓库与纳管仓库只列出变更文件，由用户决定是否提交。
