# engineering-delivery

用这套 Skill 判断工程工作下一步该做什么，以及凭什么可以交付。英文[入口](skills/engineering-delivery/SKILL.md)按任务分流；只读当前决策需要的部分。

- **目标明确、影响小的修复**：找到负责该行为的代码，做最小完整修复，跑项目必做检查和针对风险的检查即可。
- **只读调查**：先确认哪个未知量会改变结论，对照基线核实。无需预先写 Spec；影响重大的结论要由独立审查者根据原问题、证据和局限核查。
- **复杂、影响重大的改动，或用户明确要求先审 Spec**：实施前审完整方案，交付前审完整候选。通过审查不等于取得操作授权；只要求方案时，交付通过的方案就停。

## 谁负责哪一步

1. **协调者调查和冻结方案**：从支持的入口追到结果，再从共享职责反查其他调用方。说明现有机制能做什么、改动值不值得、哪些行为和职责必须保留。[Spec 审查者](skills/engineering-delivery/references/reviewers/spec-reviewer.md)在新上下文比较基线和完整提案，包括约束实现的设计决定。重大取舍交给用户；通过后保存准确版本。[如何写、冻结和修订](skills/engineering-delivery/references/workflow/spec-workflow.md)。OpenSpec 可选。
2. **实施者按冻结版工作**：已接受的规划文档只更新任务完成标记。新证据若推翻约束，暂停相关实施，保留旧版，列明修改理由、影响和失效的检查；解决需由用户决定的取舍，再对完整新版重新独立审查、冻结。可以更换满足同一约束的内部实现。
3. **独立审查者核对交付**：[实现审查者](skills/engineering-delivery/references/reviewers/implementation-reviewer.md)从原始基线核查完整候选。一方面逐条核对承诺，另一方面反查每项实质改动的依据。同一模块或行为连续三次未通过独立实现审查（每次使用新上下文），协调者和实施者就先停下局部修补，对照各轮已核实的问题，重新评估实现路线。共同原因已明确时，不必等到第三次。单个错误直接修；是否换路线看证据。只有证据说明契约本身有问题才修约。[分派、复核和放行](skills/engineering-delivery/references/workflow/review-coordination.md)。

**测试要能发现真实回归，也要放过等价实现。** 从要求或已证实的对外影响独立推导预期。已有检查能抓到同一回归就复用；断言没有保护任何义务，或保护的行为已充分覆盖，就删掉；确实会丢失必要覆盖才替换。实现违反约定就修实现并保留覆盖。模拟输入能演示后果，不能证明上游真的会产生它；合同明确要求的故障处理不必等到事故发生才测。必需和风险检查通过后，除非有新改动、失败或具体未决风险，否则就停。缺必需证据不能判通过。[怎样检查改动](skills/engineering-delivery/references/workflow/check-the-change.md)。

## 技术问题从哪里读

[架构与规模](skills/engineering-delivery/references/techniques/architecture-and-scale.md)讨论复用、归属和数据表示；[实验](skills/engineering-delivery/references/techniques/experiments.md)界定对照和测量范围；[性能](skills/engineering-delivery/references/techniques/performance-mechanisms.md)从瓶颈选机制，再验证整体结果。查论文时，按问题和已有结果选择检索服务，不预设优先级。要判断观测能推出什么，读[假设与推断](skills/engineering-delivery/references/techniques/inference.md)；要区分旧任务能否发布和谁必须清理，读[异步所有权](skills/engineering-delivery/references/techniques/async-ownership.md)。需要跨轮、跨中断交接时，读[持续调查与交付](skills/engineering-delivery/references/workflow/long-horizon-loops.md)。

## 安装、迁移与回退

仓库和 Skill 均使用新名称 `engineering-delivery`。新版只提供一个可安装目录：[skills/engineering-delivery](skills/engineering-delivery/SKILL.md)。安装时让宿主按 `engineering-delivery` 发现整个目录，包含其中的 `references/`。仓库根目录和单独的 Markdown 文件都不是安装目录。

从旧版切换时，先记下旧版的固定修订、安装链接及显式调用位置。获得切换授权后，将安装目录名称、链接目标和调用名**一起**换成新版，不同时注册两个名字。由管理器生成的配置要在它的来源处修改，再核对实际生成的链接和调用。重载后确认宿主找到的新名称确实指向已验收目录，且两份审查说明可读。

本次本机交接涉及三处：Magpie 的 `~/.config/magpie/library/skills/evidence-driven-engineering` 指向旧包；OpenCode 的 `~/.config/opencode/skills/evidence-driven-engineering` 指向前一链接；`~/.config/opencode/AGENTS.md` 显式要求旧名。切换时两处目录项改用 `engineering-delivery`，前者指向已验收版本的 `skills/engineering-delivery`，后者指向前者；同步显式调用。回退时恢复原来的两个名称、链接方向和调用，并使库链接指回旧修订 `d12f9cfc57b3570a2855633be355ec8f2e5007d4` 的 `skills/evidence-driven-engineering`。独立 worktree 中的候选可直接检查，无需切换现有安装。

## 历史材料

[来源与演变](SOURCES.md)和[旧版实验记录](evals/README.md)供追溯。记录中的结果属于当时的任务和版本，不能证明这个版本提高了 agent 的表现。
