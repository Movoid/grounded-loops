# composable-loops

一个安装目录，一份[公共入口](skills/composable-loops/SKILL.md)，按需要调用其中的流程。每个执行者先读公共约定，再读所选算子的 `SKILL.md`；包括只做一次判定的审查者。直接调用不需要先启动编排器。

- **目标明确、影响小的修复**：找到负责该行为的代码，做最小完整修复，跑项目必做检查和针对风险的检查即可。
- **只读调查**：先确认哪个未知量会改变结论，对照基线核实。无需预先写 Spec；结论影响重大，或约定的证据标准、所选方法要求独立审查时（例如复杂实验比较），要审查完整结论和底层证据。简单观察没有这项要求时可直接返回。
- **复杂、影响重大的改动，或用户明确要求先审 Spec**：实施前审完整方案，交付前审完整候选。通过审查不等于取得操作授权；只要求方案时，交付通过的方案就停。

## 怎样发现并绑定一次调用

在当前安装目录查看 `operators/*/SKILL.md` 的 `name` 和 `description`；选中某个承诺后，先读它的 `## Call signature`，再决定是否执行。目录就是当前可发现的集合，添加和移除扩展不需要改公共入口。能看见一个条目，不表示它的每个模式都能运行。

例如，“按方案做”没有说清何时停。若当前安装提供相应模式，以下是两次不同的调用：

```text
delivery#reviewed-plan(goal, baseline; context)    → ReviewedPlan，审完即停
delivery#reviewed-change(goal, baseline; context)  → ReviewedChange，须完整终验
```

这里的 `context` 给出公共入口、约束、实际权限和预算。第二种模式在完整方案审查通过后，已有实施授权就继续；没有就返回已审方案，指出缺少哪项授权，不把它叫作 ReviewedChange。只有“想用 Delivery”而意图不明确时，返回两个结果选项。输入或权限不能从 caller 身份推断。

`needs.required` 是给出承诺所不可缺的依赖，`needs.optional` 是有则使用的辅助；两组都可带 `when`。没有 OpenSpec 辅助 Skill，审查者仍能直接读冻结工件；没有冻结工件，不能以工具输出代替证据。详见[调用契约](skills/composable-loops/references/call-contract.md)。

按模式解析 `loop:`、`skill:` 和 `file:` 依赖。比如计划模式不需要实现审查器；已授权的完整交付找不到它，应返回“哪次调用 → 哪项依赖 → 哪个保证无法提供”，而非跳过终验。新增的外部算子能绑定到指定入口；普通 Skill 来自宿主已暴露的清单或显式位置。仅把所选调用的公共约定、入口、依赖和任务输入交给执行者，不传父对话或预期裁决。

[临时组合](skills/composable-loops/references/composition.md)从实际需要的证据反推下一步。同一任务追加观测，优先交给仍可用且适合的原执行者；必须换人时，先核对证据、已发生的操作、待办和占用资源。独立审查始终使用新的无诱导上下文。A、B 共同供给 X 并不代表 B 消费 A；可在同一基线并行，在临时副本验证组合。合入指定目标的审查不是整个改动的终验。同一项委派连续三次独立尝试都失败，父层在第四次前复看任务与依赖；共因已明就提前做。负测量结果和一次“需修改”的审查都是有效返回。只有不能由现有承诺提供的新决策才值得编写扩展；新目录及其 Creator 遵循一样的签名和缺依赖规则。

## 工程交付由谁负责

1. **协调者调查和冻结方案**：从支持的入口追到结果，再从共享职责反查其他调用方。说明现有机制能做什么、改动值不值得、哪些行为和职责必须保留。已绑定的独立方案审查者在新上下文比较基线和完整提案，包括约束实现的设计决定。重大取舍交给用户；通过后保存准确版本。[如何写、冻结和修订](skills/composable-loops/operators/delivery/references/spec-workflow.md)。OpenSpec 可选。
2. **实施者按冻结版工作**：已接受的规划文档只更新任务完成标记。新证据若推翻约束，暂停相关实施，保留旧版，列明修改理由、影响和失效的检查；解决需由用户决定的取舍，再对完整新版重新独立审查、冻结。可以更换满足同一约束的内部实现。
3. **独立审查者核对交付**：已绑定的独立实现审查者从原始基线核查完整候选。一方面逐条核对承诺，另一方面反查每项实质改动的依据。同一模块或行为连续三次未通过独立实现审查（每次使用新上下文），协调者和实施者就先停下局部修补，对照各轮已核实的问题，重新评估实现路线。共同原因已明确时，不必等到第三次。单个错误直接修；是否换路线看证据。只有证据说明契约本身有问题才修约。[分派、复核和放行](skills/composable-loops/operators/delivery/references/review-coordination.md)。

**测试要能发现真实回归，也要放过等价实现。** 从要求或已证实的对外影响独立推导预期。已有检查能抓到同一回归就复用；断言没有保护任何义务，或保护的行为已充分覆盖，就删掉；确实会丢失必要覆盖才替换。实现违反约定就修实现并保留覆盖。模拟输入能演示后果，不能证明上游真的会产生它；合同明确要求的故障处理不必等到事故发生才测。必需和风险检查通过后，除非有新改动、失败或具体未决风险，否则就停。缺必需证据不能判通过。[怎样检查改动](skills/composable-loops/operators/delivery/references/check-the-change.md)。

## 技术问题从哪里读

[架构与规模](skills/composable-loops/operators/delivery/references/architecture-and-scale.md)讨论复用、归属和数据表示；[实验](skills/composable-loops/operators/investigation/references/experiments.md)界定对照和测量范围；[性能](skills/composable-loops/operators/performance-optimization/references/performance-mechanisms.md)从瓶颈选机制，再验证整体结果。查论文时，按问题和已有结果选择检索服务，不预设优先级。要判断观测能推出什么，读[假设与推断](skills/composable-loops/operators/investigation/references/inference.md)；要区分旧任务能否发布和谁必须清理，读[异步所有权](skills/composable-loops/operators/delivery/references/async-ownership.md)。需要跨轮、跨中断交接时，读[持续调查与交付](skills/composable-loops/operators/investigation/references/extended-investigation.md)。

## 安装

将完整的 [skills/composable-loops](skills/composable-loops/SKILL.md) 以 `composable-loops` 注册到宿主。只注册这个根目录；调用方按需从其中的 `operators/` 发现算子，从 `references/` 读取公共约定。

## 方法来源

各项工程方法的依据和适用范围见[来源与演变](SOURCES.md)。
