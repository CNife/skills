# CNife's Agent Skills

个人收集和开发的 AI Agent Skills，按类别组织。

## 目录结构

```text
utility/               通用工具（与代理无关）
├── ael/                 AEL 规格任务入口：按任务派发到 ael skill show 的四份工作流
├── discuss-with-plannotator/ 用 plannotator 逐轮审阅并迭代方案，直到用户批准
├── local-github/        ~/github 参考库：克隆、同步、本地路径查询与按使用记录清理
├── manage-apps/         Omarchy Linux / macOS 应用装卸规范：五级降级选源、溯源卸载与残留确认门禁
├── manage-skills/       技能创建与修改分流：全局 CNife/skills 仓、项目 .agents/skills/ 与第三方技能拦截
├── plain-speak/         重讲一遍：把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇
├── pr/                  撰写 PR 正文：摘要视图菜单、修改前后证据与合并风险模板
├── setup-repo/          仓库搭建：定义规范仓库状态（骨架、门禁、交付、AGENTS.md、领域资产、文档分层）并按仓库类型收敛
└── yadm/                个人 dotfiles 管理

methodology/         方法论（组合并强化 agent 工作方式的技能）
├── ast-grep-lint/              用 ast-grep 建立单文件结构边界规则库、元规则自检与基线棘轮
├── correct/                     把 agent 反复犯的错变成不可能再犯：架构、类型检查、测试、文档
├── create-verification-skill/   为项目生成验证技能：驱动真实应用、留证据、铺功能地图
├── delete-comments/             清零第一方源码注释：四类归类、决策迁 AEL、借口开 issue、预算棘轮防回潮
├── domain-modeling/             领域建模：统一术语、懒建 GLOSSARY[-MAP]
├── feature-guide/               面向用户的特性指南：三步上手、配方组装器、JTBD 案例、正反例最佳实践与选型边界
├── in-your-own-words/           用自己的话复述用户目标与要解决的问题
├── maintain-verification-skill/ 定期维护验证技能与功能地图：并行读源码、逐个实测、最多一个 PR
├── prune-docs/                  将面向 Agent 的仓库文档下沉为机械守卫，清除确定性冗余，并按加载成本实证剪枝
├── reframe/                     教用户用专家词说清在做什么，借邻近领域，再重写描述
└── sharpen/                     把任务改深而不是改大，再据此重写提示词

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
| [discuss-with-plannotator](./utility/discuss-with-plannotator) | 用 plannotator 逐轮批注并迭代方案直到通过（规划委托给 think 技能） |
| [local-github](./utility/local-github) | 查 GitHub 代码时先克隆到 ~/github 参考库再本地读，不用 curl 抓远端文件；并管理该参考库（clone / sync / ensure / path / list / rename / prune，含按会话记录清理长期未用副本） |
| [manage-apps](./utility/manage-apps) | 安装、卸载、彻底清理或迁移 Omarchy Linux / macOS 上的 CLI 与桌面应用：系统包管理器与 mise 优先选源，卸载前全渠道溯源并经确认后清理残留 |
| [manage-skills](./utility/manage-skills) | 创建或修改 Agent 技能时调用：禁止直接编辑 ~/.agents/skills/，按归属分流到 CNife/skills 全局仓（经 skill-manager 同步）、项目 .agents/skills/ 或拦截第三方技能并报告 |
| [plain-speak](./utility/plain-speak) | 对话中 Agent 冒出自造黑话、或用户表示没看懂时调用——把整件事重新讲清楚，并把自造黑话换成项目术语、行业标准术语或日常词汇 |
| [pr](./utility/pr) | 撰写 PR 正文时使用：提供摘要视图菜单、修改前后证据与合并风险模板 |
| [setup-repo](./utility/setup-repo) | 定义适合 agent 开发的规范仓库状态（骨架、门禁、交付、AGENTS.md、领域资产、文档受众分层），并在空仓新建或旧仓校准时按仓库类型向该状态收敛 |
| [yadm](./utility/yadm) | 按个人约定管理 yadm dotfiles、alternates、transcrypt 与 bootstrap，并直接提交推送 main |

### methodology/

| Skill | 描述 |
|-------|------|
| [ast-grep-lint](./methodology/ast-grep-lint) | 用 ast-grep 建立单文件结构边界规则库、元规则自检与基线棘轮，并接入分级门禁 |
| [correct](./methodology/correct) | 把 agent 在本仓库反复犯的错变成不可能再犯：先架构，再类型与检查，最后才是文档 |
| [create-verification-skill](./methodology/create-verification-skill) | 为项目生成验证技能：按用户路径启动并驱动真实应用、留下证据，并铺出可维护的功能地图 |
| [delete-comments](./methodology/delete-comments) | 清零第一方源码注释：四类归类，决策迁 AEL，借口开 issue，并用注释预算棘轮防止回潮 |
| [domain-modeling](./methodology/domain-modeling) | 厘清或统一项目业务术语、新建或更新 GLOSSARY.md / GLOSSARY-MAP.md 时加载 |
| [feature-guide](./methodology/feature-guide) | 为产品或代码库特性生成面向用户的交互式指南：三步上手、可复制配方组装器、JTBD 实战案例、正反例最佳实践与选型边界 |
| [in-your-own-words](./methodology/in-your-own-words) | 用自己的话复述用户的目标与要解决的问题 |
| [maintain-verification-skill](./methodology/maintain-verification-skill) | 定期维护项目验证技能与功能地图：按功能并行读源码、逐个实测，最多产出一个经过验证的修正 PR |
| [prune-docs](./methodology/prune-docs) | 将面向 Agent 的仓库工程文档下沉为机械守卫，清除确定性冗余，并按实际加载成本对剩余常驻文本执行实证剪枝 |
| [reframe](./methodology/reframe) | 教用户用领域专家词说清自己在做什么，借邻近领域已解决的同类问题，再用新词重写描述 |
| [sharpen](./methodology/sharpen) | 把任务改深而不是改大，再据此重写提示词 |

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
