# evidence-driven-engineering

面向复杂工程任务的方法论 Skill：在选定表示和接口前核算可信规模下的成本，调查已有实现，
再用适当的原型、测量和独立审查修正方案，最后核对集成与交付版本。经验来自
praying-skeleton-locator 的开发与算法研究，正文已经整理为通用流程。

## 结构

```text
evidence-driven-engineering/
├── README.md
├── SOURCES.md
├── skills/
│   └── evidence-driven-engineering/
│       ├── SKILL.md
│       └── references/
│           ├── architecture-and-scale.md
│           ├── experiments.md
│           ├── model-and-lifecycle.md
│           └── independent-review.md
└── evals/
    ├── README.md
    ├── REPORT.md
    ├── ARCHITECTURE_REPORT.md
    ├── FLASH_ARCHITECTURE_REPORT.md
    ├── architecture-cases.json
    ├── evals.json
    ├── comprehension.json
    ├── check_session.py
    └── files/
```

入口是英文 [SKILL.md](skills/evidence-driven-engineering/SKILL.md)，包含六个决策阶段。
架构与规模、量化实验、模型与异步生命周期、独立审查的细节拆为四个参考文件，按任务读取。
Skill 本体没有执行脚本或自动安装功能；仓库中的检查程序只服务于其评估材料。

## 使用

将 `skills/evidence-driven-engineering` 放入所用 agent 支持的 Skill 目录即可。
当前源码位于 `~/Dev/Agent/custom-skills/evidence-driven-engineering`。
本次修订只更新此处源码及旧 AGENTS 入口，没有执行全局安装或修改模型配置。

适用于复杂实现、规模增长、陌生系统、算法选择、性能优化、重要故障及需要独立审查的修改。
简单编辑按影响执行相应检查。具体工具的命令、参数和权限要求仍由对应的工具 Skill 提供；
论文调查按问题与结果选择当前可用的 Ai2 Asta、Exa、`paper-search` 等工具，不预设服务优先级。

`/home/MoonVoid/Dev/Agent/workspace/AGENTS/AGENTS.md` 中先前新增的长章节已迁入本仓库，
该文件只保留简短加载入口。其他长期规则保持原样。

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

迁移对应关系和项目证据入口见 [SOURCES.md](SOURCES.md)。
