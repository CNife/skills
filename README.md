# CNife's Agent Skills

个人收集和开发的 AI Agent Skills，按类别组织。

## 目录结构

```text
knowledge/           个人知识系统
└── daily-recap/       今日会话聚合成日报，写入 Obsidian 工作日志/日记

utility/               通用工具（与代理无关）
├── handoff/             跨窗口接力：把当前会话压缩成临时交接文档，供新会话继续
├── local-github/        ~/github 参考库：克隆、同步与本地路径查询
├── models-dev-query/    AI 模型规格查询
├── plain-speak/         重讲一遍：把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇
├── setup-repo/          仓库搭建：新建本地工作区并配好工程技能文档，已有仓库只补配置
├── tern-guide/          Tern 终端：pane/block 编排、配置与文档导航
├── treehouse/           Git worktree 池管理
└── yadm/                个人 dotfiles 管理

methodology/         方法论（组合并强化 agent 工作方式的技能）
├── codebase-design/     设计深模块：接口、接缝与端到端验证
├── delete-comments/     清零第一方源码注释：四类归类、决策迁 ADR、借口开 issue、预算棘轮防回潮
├── domain-modeling/     领域建模：统一术语、懒建 GLOSSARY 与 ADR
├── skill-design/        写或改技能：判 agent 缺什么，定每类技能的正文重点
└── writing-for-agents/  写或改技能、AGENTS.md / CLAUDE.md 与 agent 文档：指针、负载、层级、完成标准与剪枝

.archive/            不再维护的历史技能
```

## 安装

使用 skill-manager 声明式管理：

```bash
skill-manager --global source add CNife/skills       # 添加本仓库为源
skill-manager --global enable CNife/skills <skill>   # 启用所需技能
skill-manager --global sync                          # 同步到 ~/.agents/skills/
```

## 可用 Skills

### knowledge/

| Skill | 描述 |
|-------|------|
| [daily-recap](./knowledge/daily-recap) | 整理所有机器上的 Pi/OMP 会话，按主题聚合成结构化日报，写入 Obsidian 工作日志或个人日记 |

### utility/

| Skill | 描述 |
|-------|------|
| [handoff](./utility/handoff) | 将当前会话压缩成临时交接文档写入系统临时目录，供新窗口接力继续 |
| [local-github](./utility/local-github) | 查 GitHub 代码时先克隆到 ~/github 参考库再本地读，不用 curl 抓远端文件；并管理该参考库（clone / sync / ensure / path / list / rename） |
| [models-dev-query](./utility/models-dev-query) | 查询 models.dev 数据库 - 模型规格、定价、上下文限制、提供商 API 端点 |
| [plain-speak](./utility/plain-speak) | 对话中 Agent 冒出自造黑话、或用户表示没看懂时调用——把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇 |
| [setup-repo](./utility/setup-repo) | 新建本地工作区并配好工程技能文档；已有仓库则只补配置 |
| [tern-guide](./utility/tern-guide) | 教 Agent 操作 Tern 终端：pane/block/host 编排、把命令开在可见窗格、配置与按需查文档 |
| [treehouse](./utility/treehouse) | 教 Agent 使用 Treehouse CLI 获取、租用和归还 worktree |
| [yadm](./utility/yadm) | 按个人约定管理 yadm dotfiles、alternates、transcrypt 与 bootstrap，并直接提交推送 main |

### methodology/

| Skill | 描述 |
|-------|------|
| [codebase-design](./methodology/codebase-design) | 设计或重构模块接口、划分代码接缝、扫描代码库深化机会或评估模块可测性与 AI 可导航性时加载 |
| [delete-comments](./methodology/delete-comments) | 清零第一方源码注释：四类归类，决策迁 ADR，借口开 issue，并用注释预算棘轮防止回潮 |
| [domain-modeling](./methodology/domain-modeling) | 厘清或统一项目业务术语、新建或更新 GLOSSARY.md / GLOSSARY-MAP.md、或判断是否沉淀 docs/adr/ 架构决策时加载 |
| [skill-design](./methodology/skill-design) | 写或改技能时调用：判断 agent 缺什么、每类技能正文该有什么 |
| [writing-for-agents](./methodology/writing-for-agents) | 写或改技能、AGENTS.md / CLAUDE.md 与 agent 按需参考文档：用指针、负载、信息层级、完成标准与剪枝纪律让 agent 每次走同一条路 |

## 开发

```bash
git clone https://github.com/CNife/skills.git && cd skills
uv tool install pre-commit       # 全局工具，不依赖项目环境
pre-commit install               # 安装 git hooks
pre-commit run --all-files       # 跑一遍全部检查
```

检查项见 `.pre-commit-config.yaml`，ruff 规则与取舍理由见 `.ruff.toml`；`.archive/` 是冻结的历史技能，不参与检查。

## License

MIT
