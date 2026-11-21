# evidence-driven-engineering

面向复杂工程任务的方法论 Skill：主动构建并持续推进可验证的长程 Loop，按实际瓶颈选择
性能方法，在选定表示和接口前核算可信规模下的成本。用原型、测量和独立审查修正方案，
核对集成与交付版本，并从一开始设计可复用的中间资产。经验来自
praying-skeleton-locator 的开发与算法研究，正文已经整理为通用流程。

当前源码采用已实际测试的 v8：66 行入口，六份参考按需读取。本轮没有更新安装版本。
后续实际测试统一使用 `Conpera-GPT/gpt-5.6-luna`。开发诊断有局部优势和未完成的契约；
新题确认与同一项目的三阶段接续已经完成，最终功能结果平局，完整性能结果混合。
**尚未达到或证明“多数覆盖任务交付质量优于无 Skill”的目标**；保留较轻候选不构成效果保证。
持续试验的结果、反例与下一步见 [当前证据](evals/CONTINUOUS_REPORT.md)。
当前边界见 [评估材料](evals/README.md)；历史小样本不与新候选合并为效果分数。

## 结构

```text
evidence-driven-engineering/
├── README.md
├── SOURCES.md
├── skills/
│   └── evidence-driven-engineering/
│       ├── SKILL.md
│       └── references/
│           ├── long-horizon-loops.md
│           ├── performance-mechanisms.md
│           ├── architecture-and-scale.md
│           ├── experiments.md
│           ├── model-and-lifecycle.md
│           └── independent-review.md
└── evals/
    ├── README.md
    ├── CONTINUOUS_REPORT.md
    ├── REPORT.md
    ├── ARCHITECTURE_REPORT.md
    ├── FLASH_ARCHITECTURE_REPORT.md
    ├── LONG_HORIZON_REPORT.md
    ├── LUNA_LONG_HORIZON_REPORT.md
    ├── architecture-cases.json
    ├── evals.json
    ├── comprehension.json
    ├── check_session.py
    └── files/
```

入口是英文 [SKILL.md](skills/evidence-driven-engineering/SKILL.md)，帮助根据当前疑点决定下一项行动与检查。
长程自主迭代、性能技术、架构与规模、量化实验、模型与异步生命周期、独立审查拆为六个参考文件，按任务读取。
Skill 本体没有执行脚本或自动安装功能；仓库中的检查程序只服务于其评估材料。

## 使用

将 `skills/evidence-driven-engineering` 放入所用 agent 支持的 Skill 目录即可。
当前源码位于 `~/Dev/Agent/custom-skills/evidence-driven-engineering`。
当前修订只更新此处源码和评估材料，没有执行全局安装或修改模型配置；旧 AGENTS 入口的迁移记录见来源文件。

适用于复杂实现、规模增长、陌生系统、算法选择、性能优化、重要故障及需要独立审查的修改。
简单编辑按影响执行相应检查。具体工具的命令、参数和权限要求仍由对应的工具 Skill 提供；
论文调查按问题与结果选择当前可用的 Ai2 Asta、Exa、`paper-search` 等工具，不预设服务优先级。

`/home/MoonVoid/Dev/Agent/workspace/AGENTS/AGENTS.md` 中先前新增的长章节已迁入本仓库，
该文件只保留简短加载入口。其他长期规则保持原样。

复杂或有重大后果的工程任务（含只读调查和建议），在权限和工具允许时用全新子会话做对抗式盲审。审查先给契约与候选结果，
不提供作者诊断、修改理由和先前结论。审查员给出可复现的结果或可达性证据；主 agent 核实再决定是否
修复。每次修复后默认回到报告问题的审查会话，验证修复并继续审查；还有问题就继续复用该会话。
复核收敛后再开全新会话做独立验收；复用会话不算盲审终验。
代码经盲审迭代并首次通过后，还要回看完整改动，判断能否简化整体逻辑和结构，再由全新审查员验收。
无法完成此门槛时，交代已做检查和剩余缺口，不宣称正式通过盲审。

## 验证方式

[evals.json](evals/evals.json) 定义两个实际任务：从原始运行记录生成发布判断及数值摘要，
以及修复后台会话并运行测试。输入保存在 `evals/files/`，预期结果和判据不提供给执行 agent。
`check_session.py` 可以独立执行修复产物的行为检查；其中成功后完成清理是一项明确标注的
作者政策假设，任务未规定的政策差异不能直接判为契约错误。

原来的十道情境题保留为 [comprehension.json](evals/comprehension.json)，用于理解检查。
它们带有预期答案，不作为实际任务的执行记录。需要行为证据且已授权对照任务时，再快照
旧版与修订版、使用相同输入执行并独立比较；一般修订按风险和用户时间预算选择检查。

2026-10-21 的实际任务执行与局限见 [原评估报告](evals/REPORT.md)，历史材料保持不变。
2026-10-22 的架构经验修订按用户要求采用轻量验证，见
[修订记录](evals/ARCHITECTURE_REPORT.md)与[七个判断情境](evals/architecture-cases.json)。
它们用于检查方法和边界，不证明工程执行质量、成本、速度或触发准确率得到提高。

随后按用户授权，以指定 Flash 模型对两个小工程任务分别执行旧版／修订版各一次。
公开检查均通过；源码复核及补充检查记录了局部差异，没有发现需继续改写指令的通用缺口。
输入、独立检查、匿名审查和结论限制见[小样本工程对照](evals/FLASH_ARCHITECTURE_REPORT.md)。

2026-10-23 的主题是长程 Loop：主动构建验证路径、根据结果选择下一步、设计可复用中间
资产、修复实验自身并记录停止证据。配套的两个新轻量任务分别进行有 Skill／无 Skill 对照，
不沿用旧版／新版比较。原始工程经验与验证来源继续记录在 SOURCES；当前 Flash 批次结果、
实际指令迭代和局限见[长程 Loop 评估报告](evals/LONG_HORIZON_REPORT.md)。用户随后指定的
Luna 使用冻结 v3，作为[独立追加批次](evals/LUNA_LONG_HORIZON_REPORT.md)记录。

上一轮最终 v4 按用户要求进一步明确：保留模型原有判断，避免强制流程；改善按预先确定的用户目标
衡量，规模能力、峰值资源与后续响应可以优先于小规模计时。v4 只新增静态核对，实际执行
证据覆盖到 v3。小样本结果混合，尚未证明在大多数任务上有收益或保证能力不下降。

迁移对应关系和项目证据入口见 [SOURCES.md](SOURCES.md)。
