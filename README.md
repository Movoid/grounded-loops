# evidence-driven-engineering

面向复杂工程任务的方法论 Skill：先调查已有实现与研究，再用原型、量化比较和独立盲审
持续修正方案，最后接入现有工程并核对交付版本。经验来自 praying-skeleton-locator 的
开发与算法研究，正文已经整理为通用流程。

## 结构

```text
evidence-driven-engineering/
├── README.md
├── SOURCES.md
├── skills/
│   └── evidence-driven-engineering/
│       ├── SKILL.md
│       └── references/
│           ├── experiments.md
│           ├── model-and-lifecycle.md
│           └── independent-review.md
└── evals/
    ├── README.md
    ├── REPORT.md
    ├── evals.json
    ├── comprehension.json
    ├── check_session.py
    └── files/
```

入口是英文 [SKILL.md](skills/evidence-driven-engineering/SKILL.md)，包含六个决策阶段。
量化实验、模型与异步生命周期、独立审查的细节拆为三个参考文件，按任务读取。
Skill 本体没有执行脚本或自动安装功能；仓库中的检查程序只服务于其评估材料。

## 使用

将 `skills/evidence-driven-engineering` 放入所用 agent 支持的 Skill 目录即可。
本次仅创建仓库，没有安装到全局 Skill 目录或修改工具配置。

适用于复杂实现、陌生系统、算法选择、性能优化、重要故障及需要独立审查的修改。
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
它们带有预期答案，不作为实际任务的执行记录。修改 Skill 时应快照旧版和修订版，使用相同
原始材料分别执行，隔离输出，再检查产物、运行独立验证并进行匿名比较。

本轮真实执行与局限见 [评估报告](evals/REPORT.md)。单次小样本检验不能证明普遍收益，
也没有测得对不同模型的改善；本轮不测自动触发准确率。项目历史实验只支持经验来源。

迁移对应关系和项目证据入口见 [SOURCES.md](SOURCES.md)。
