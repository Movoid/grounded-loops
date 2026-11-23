# evidence-driven-engineering

这套 Skill 指导 agent 处理复杂工程任务：先找出哪个问题会影响方案选择，再用原型、测量或独立审查来回答它，根据结果决定下一步。
做性能优化时，先测出瓶颈；选择数据表示和接口前，先按项目实际需要支持的规模估算成本。
从一开始就保存可复用的输入和中间结果，交付前确认交给用户的版本就是集成并验证过的版本。

旧版的对照结果见[当前证据](evals/CONTINUOUS_REPORT.md)，适用范围见[评估材料](evals/README.md)。这些结果不能证明当前版本在多数任务上比不用 Skill 更好。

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
│           ├── spec-workflow.md
│           ├── spec-reviewer.md
│           ├── independent-review.md
│           └── implementation-reviewer.md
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
持续迭代、性能、架构、实验、生命周期和审查都有单独的参考文档，按需阅读。Spec 审查者和实现审查者各有一份说明；负责整合结果的人另有一份指南，说明怎样分派审查、核实发现和决定是否通过。
Skill 本体没有执行脚本或自动安装功能；仓库中的检查程序只服务于其评估材料。

## 使用

将 `skills/evidence-driven-engineering` 放入所用 agent 支持的 Skill 目录即可。
当前源码位于 `~/Dev/Agent/custom-skills/evidence-driven-engineering`。
本机已安装的 Skill 目录通过符号链接指向这里，修改源码即可生效，下次加载时可见。迁移记录见下方的来源文件。

适用于复杂实现、规模增长、陌生系统、算法选择、性能优化、重要故障及需要独立审查的修改。
简单编辑按影响执行相应检查。具体工具的命令、参数和权限要求仍由对应的工具 Skill 提供；论文调查按问题与结果选择当前可用的 Ai2 Asta、Exa、`paper-search` 等工具，不预设服务优先级。

### 复杂改动如何放行

1. **先查谁已经在做。** 从用户入口追到结果，再从共享资源反查其他调用方。先查现有机制能满足哪些要求。若打算把职责交给其他组件或再做一套，说明原有做法缺什么。[调查方法](skills/evidence-driven-engineering/references/architecture-and-scale.md#make-boundaries-reflect-ownership)
2. **先审这个改动值不值得做。** 写清要改什么、哪些行为和职责应保留，以及如何验收。[Spec 审查者](skills/evidence-driven-engineering/references/spec-reviewer.md) 对照基线调查；即使提案可行，若沿用或扩展现有机制明显更合适，也要给出证据、代价和建议。重大取舍由用户决定。约束实现的设计条款随完整 Spec 一起审查、冻结。
3. **按冻结版实施。** 在已接受的计划文档中，日常只更新任务完成标记。换用行为相同的辅助函数，不必修改 Spec。若要改变职责、兼容承诺或验收条件，须暂停受影响的工作，保留旧版，并说明新证据、拟改内容和影响。独立审查者在新上下文中通过完整新版、且新版已冻结后，才能继续。不能事后改写预期让失败变成通过。[冻结与修订 Spec](skills/evidence-driven-engineering/references/spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm)
4. **再审实际做了什么。** [实现审查者](skills/evidence-driven-engineering/references/implementation-reviewer.md) 在全新上下文中对照原始基线检查完整改动：逐项核对承诺，再反查每项实质行为变化是否有依据。模拟输入能验证后果，不能独立证明上游会产生它。勾选任务不能替代运行证据或独立盲审的结论。

**测试要能识别真实回归，也要放过等价实现。** 从要求或有证据的对外影响推导预期，不要照抄现有代码的结果。已有检查能发现同一回归就复用。断言若只限制写法，且不保护任何要求，或它保护的行为已有充分覆盖，就删掉；删后确实会漏掉重要回归，才改为检查相应行为。要求明确约束内部细节时就测该约束；若内部细节的重要性来自已证实的外部后果，优先直接测后果。违反要求就修实现，保留覆盖。

用例能构造某个条件，并不说明受支持的路径能产生它。用要求、源码调用路径或实际观察核实；明确要求处理的条件不必等事故发生才测。条件已被排除，就撤回对该路径的判断；仍不确定，就说明缺什么证据。必做检查和针对已知风险的检查通过后就停，除非改动、失败或具体未决风险使再测一次能回答新的问题。缺少必需证据不能算通过。

同一模块或行为连续三次未通过独立实现审查时，先停下局部修补，合看有效报告；共同原因已明确时不必等到第三次。单个实现错误就修实现；Spec 仍成立但同一思路反复出错，就在冻结的约束内重选实现路线。只有新证据表明契约本身冲突或明显不合适，才启动修约。详见[重复失败的处理](skills/evidence-driven-engineering/references/independent-review.md#when-the-same-module-keeps-failing)。

## 验证方式

[执行任务](evals/evals.json)用独立判据检查交付物；[理解题](evals/comprehension.json)只能检验读者如何解释规则。区分明确要求与评估者自己的假设。需要衡量实际效果且已获授权时，用相同输入分别执行待比较的版本，再独立检查结果。日常修订按风险和用户的时间预算选择检查。

原始数据、版本、方法及局限留在各自的记录中：

- [原评估报告](evals/REPORT.md)、[架构修订记录](evals/ARCHITECTURE_REPORT.md)与[判断情境](evals/architecture-cases.json)
- [小样本工程对照](evals/FLASH_ARCHITECTURE_REPORT.md)、[长程任务评估](evals/LONG_HORIZON_REPORT.md)及[独立追加批次](evals/LUNA_LONG_HORIZON_REPORT.md)

迁移对应关系和项目证据入口见 [SOURCES.md](SOURCES.md)。
