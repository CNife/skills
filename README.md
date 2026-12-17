# CNife's Agent Skills

个人收集和开发的 AI Agent Skills，按类别组织。

## 目录结构

```text
utility/               通用工具（与代理无关）
├── ael/                 AEL 规格任务入口：按任务派发到 ael skill show 的四份工作流
├── discuss-with-plannotator/ 用 plannotator 逐轮审阅并迭代方案，直到用户批准
├── handoff/             跨窗口接力：把当前会话压缩成临时交接文档，供新会话继续
├── local-github/        ~/github 参考库：克隆、同步、本地路径查询与按使用记录清理
├── manage-apps/         Omarchy Linux / macOS 应用装卸规范：五级降级选源、溯源卸载与残留确认门禁
├── meeting-minutes/     会议录音整理：ffmpeg 重叠切分、直读音频、按需结合 dingtalk-reader 核对人名与输出纪要
├── models-dev-query/    AI 模型规格查询
├── plain-speak/         重讲一遍：把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇
├── setup-repo/          仓库搭建：新建本地工作区并配好工程技能文档，已有仓库只补配置
├── tern-guide/          Tern 终端：pane/block 编排、配置与文档导航
├── treehouse/           Git worktree 池管理
└── yadm/                个人 dotfiles 管理

methodology/         方法论（组合并强化 agent 工作方式的技能）
├── blast-radius/                改动落地前找出 diff 之外的破坏面，并用真代码证明关键安全事实
├── codebase-design/             设计深模块：接口、接缝与端到端验证
├── correct/                     把 agent 反复犯的错变成不可能再犯：架构、类型检查、测试、文档
├── create-verification-skill/   为项目生成验证技能：驱动真实应用、留证据、铺功能地图
├── delete-comments/             清零第一方源码注释：四类归类、决策迁 ADR、借口开 issue、预算棘轮防回潮
├── domain-modeling/             领域建模：统一术语、懒建 GLOSSARY 与 ADR
├── how/                         讲清子系统怎么工作：架构、运行流程、上手心智模型
├── in-your-own-words/           用自己的话复述用户的目标与问题，动手前对齐理解
├── maintain-verification-skill/ 定期维护验证技能与功能地图：并行读源码、逐个实测、最多一个 PR
├── reframe/                     教用户用专家词说清在做什么，借邻近领域，再重写描述
├── sharpen/                     把任务改深而不是改大，再据此重写提示词
├── skill-design/                写或改技能：判 agent 缺什么，定每类技能的正文重点
├── teach/                       把一件事讲明白：调用 how 与 why，揉成一次平实叙述
├── why/                         从提交与 PR 记录回答设计取舍，引用作者原话
└── writing-for-agents/          写或改技能、AGENTS.md / CLAUDE.md 与 agent 文档：指针、负载、层级、完成标准与剪枝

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

### utility/

| Skill | 描述 |
|-------|------|
| [ael](./utility/ael) | AEL 规格任务入口：按任务派发到 ael skill show 的 understand / init / edit / code |
| [discuss-with-plannotator](./utility/discuss-with-plannotator) | 用 plannotator 起草、批注并逐轮迭代方案直到通过 |
| [handoff](./utility/handoff) | 将当前会话压缩成临时交接文档写入系统临时目录，供新窗口接力继续 |
| [local-github](./utility/local-github) | 查 GitHub 代码时先克隆到 ~/github 参考库再本地读，不用 curl 抓远端文件；并管理该参考库（clone / sync / ensure / path / list / rename / prune，含按会话记录清理长期未用副本） |
| [manage-apps](./utility/manage-apps) | 安装、卸载、彻底清理或迁移 Omarchy Linux / macOS 上的 CLI 与桌面应用：系统包管理器与 mise 优先选源，卸载前全渠道溯源并经确认后清理残留 |
| [meeting-minutes](./utility/meeting-minutes) | 分析会议录音并整理会议内容、结论与行动分工时调用：用 ffmpeg 重叠切分后直接听取音频，按需结合 dingtalk-reader 核对人名与背景，输出聊天摘要或独立 HTML 纪要 |
| [models-dev-query](./utility/models-dev-query) | 查询 models.dev 数据库 - 模型规格、定价、上下文限制、提供商 API 端点 |
| [plain-speak](./utility/plain-speak) | 对话中 Agent 冒出自造黑话、或用户表示没看懂时调用——把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇 |
| [setup-repo](./utility/setup-repo) | 新建本地工作区并配好工程技能文档；已有仓库则只补配置 |
| [tern-guide](./utility/tern-guide) | 教 Agent 操作 Tern 终端：pane/block/host 编排、把命令开在可见窗格、配置与按需查文档 |
| [treehouse](./utility/treehouse) | 教 Agent 使用 Treehouse CLI 获取、租用和归还 worktree |
| [yadm](./utility/yadm) | 按个人约定管理 yadm dotfiles、alternates、transcrypt 与 bootstrap，并直接提交推送 main |

### methodology/

| Skill | 描述 |
|-------|------|
| [blast-radius](./methodology/blast-radius) | 改动落地前找出 diff 之外会被打破的地方，并把安全所依赖的关键事实用真代码证明 |
| [codebase-design](./methodology/codebase-design) | 设计或重构模块接口、划分代码接缝、扫描代码库深化机会或评估模块可测性与 AI 可导航性时加载 |
| [correct](./methodology/correct) | 把 agent 在本仓库反复犯的错变成不可能再犯：先架构，再类型与检查，最后才是文档 |
| [create-verification-skill](./methodology/create-verification-skill) | 为项目生成验证技能：按用户路径启动并驱动真实应用、留下证据，并铺出可维护的功能地图 |
| [delete-comments](./methodology/delete-comments) | 清零第一方源码注释：四类归类，决策迁 ADR，借口开 issue，并用注释预算棘轮防止回潮 |
| [domain-modeling](./methodology/domain-modeling) | 厘清或统一项目业务术语、新建或更新 GLOSSARY.md / GLOSSARY-MAP.md、或判断是否沉淀 docs/adr/ 架构决策时加载 |
| [how](./methodology/how) | 讲清子系统怎么工作：架构、运行流程、上手心智模型，以及放置与分层问题 |
| [in-your-own-words](./methodology/in-your-own-words) | 用自己的话复述用户的目标与要解决的问题，动手前先对齐理解 |
| [maintain-verification-skill](./methodology/maintain-verification-skill) | 定期维护项目验证技能与功能地图：按功能并行读源码、逐个实测，最多产出一个经过验证的修正 PR |
| [reframe](./methodology/reframe) | 教用户用领域专家词说清自己在做什么，借邻近领域已解决的同类问题，再用新词重写描述 |
| [sharpen](./methodology/sharpen) | 把任务改深而不是改大，再据此重写提示词 |
| [skill-design](./methodology/skill-design) | 写或改技能时调用：判断 agent 缺什么、每类技能正文该有什么 |
| [teach](./methodology/teach) | 把一件事讲明白：它是什么、怎么运转、为什么这样建；调用 how 与 why 并揉成一次平实叙述 |
| [why](./methodology/why) | 从提交与 PR 记录回答设计取舍：为什么这样做，引用作者原话，标出自己的推断 |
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
