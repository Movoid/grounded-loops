# composable-loops

一个安装目录，一份[公共入口](skills/composable-loops/SKILL.md)，按需要调用其中的流程。每个执行者先读公共约定，再读所选算子的 `SKILL.md`；包括只做一次判定的审查者。直接调用不需要先启动编排器。

- **目标明确、影响小的修复**：找到负责该行为的代码，做最小完整修复，跑项目必做检查和针对风险的检查即可。
- **只读调查**：先找出哪个未知量会改变结论，再对照基线核实。无需预先写 Spec；但结论影响重大，或约定的证据标准要求独立审查，或所选方法要求独立审查时（例如复杂实验比较），要审查完整结论和底层证据。简单观察若不在上述之列，可直接返回。
- **复杂、影响重大的改动，或用户明确要求先审 Spec**：实施前审完整方案，交付前审完整候选。通过审查不等于取得操作授权；只要求方案时，交付通过的方案就停。

## 怎样发现并绑定一次调用

在当前安装目录查看 `operators/*/SKILL.md` 的 `name` 和 `description`；先说清想拿回的是观测结论、一次裁决、完整改动，还是几个结果的组合，再按实际安装的说明寻找匹配项。选中某个承诺后，先读它的 `## Call signature`，再决定是否执行。目录就是当前可发现的集合，添加和移除扩展不需要改公共入口。能看见一个条目，不表示它的每个模式都能运行。

例如，“按方案做”没有说清何时停。若当前安装提供相应模式，以下是两次不同的调用：

```text
delivery#reviewed-plan(goal, baseline; context)    → ReviewedPlan，审完即停
delivery#reviewed-change(goal, baseline; context)  → ReviewedChange，须完整终验
```

这里的 `context` 给出公共入口、约束、实际权限和预算。两种模式都可选传 `source_evidence` 指向已有材料；调用人不必在入口提供尚未产生的候选检查结果。Delivery 会分别为审查者备齐证据：方案审查用基线与提案的依据，候选审查用精确候选上的检查及其局限。第二种模式在完整方案审查通过后，已有实施授权就继续；没有就返回已审方案，指出缺少哪项授权，不把它叫作 ReviewedChange。只有“想用 Delivery”而意图不明确时，返回两个结果选项。输入或权限不能从 caller 身份推断。

`needs.required` 是给出承诺所不可缺的依赖，`needs.optional` 是有则使用的辅助；两组都可带 `when`。没有 OpenSpec 辅助 Skill，审查者仍能直接读冻结工件；没有冻结工件，不能以工具输出代替证据。详见[调用契约](skills/composable-loops/references/call-contract.md)。

只交方案时，不调用候选终验 `implementation-review#change`。若已有证据足够，或方案只是约定以后怎样测量，就不必为此新做比较。但如果**决定方案本身**需要新做复杂比较，`investigation#finding` 还要把比较结论交给 `implementation-review#finding` 独立审查。裁剪安装缺少这个模式且没有匹配的外部绑定时，指出哪项比较和哪个方案决定因此受阻。

依赖按所选模式解析：外部算子可显式绑定到指定入口，普通 Skill 来自宿主清单或显式位置，必读文件要能定位。给执行者提供公共约定、所选入口、依赖和任务输入；给独立审查者的材料不含父对话或预期裁决。

[临时组合](skills/composable-loops/references/composition.md)从实际需要的证据反推下一步。同一任务追加观测，优先交给仍可用且适合的原执行者；必须换人时，先核对证据、已发生的操作、待办和占用资源。独立审查始终使用新的无诱导上下文。一个交付任务可以有多个审查者；需要有人对跨任务依赖、资源占用或合成结果负责时才需要编排。A、B 都向 X 提供输入，并不表示 B 要消费 A 的结果；两者可在同一基线并行，在临时副本验证组合。合入指定目标的审查不是整个改动的终验。

重试分开计数：委派任务成功，只重置该任务的计数；整体验收中，审查者确认先前被驳回的模块或行为通过，才重置对应的驳回计数。别处的成功不打断这两种计数。同一项委派连续三次独立尝试都失败时，父层在第四次前复看任务与依赖；共同原因已经明确，就提前复看。负测量结果和一次“需修改”的审查都是有效返回。只有不能由现有承诺提供的新决策才值得编写扩展；新目录及其 Creator 遵循一样的签名和缺依赖规则。

## 工程交付由谁负责

1. **协调者调查和冻结方案**：从支持的入口追到结果，再从共享职责反查其他调用方。说明现有机制能做什么、改动值不值得、哪些行为和职责必须保留。如果故障发生前已有操作生效，追到真正决定恢复的人或组件，说明它看到的状态和仍然允许的动作。方案送审前，说明每项必要的性能或质量测量由谁使用、用来做什么：报告结果、触发调查，还是决定能否验收。仅用于报告时，不必虚设阈值。已绑定的独立方案审查者在新上下文比较基线和完整提案，包括约束实现的设计决定。重大取舍交给用户；通过后保存准确版本。[如何写、冻结和修订](skills/composable-loops/operators/delivery/references/spec-workflow.md)。OpenSpec 可选。
2. **实施者按冻结版工作**：已接受的规划文档只更新任务完成标记。新证据若推翻约束，暂停相关实施，保留旧版，列明修改理由、影响和失效的检查；解决需由用户决定的取舍，再对完整新版重新独立审查、冻结。可以更换满足同一约束的内部实现。
3. **独立审查者核对交付**：已绑定的独立实现审查者从原始基线核查完整候选。一方面逐条核对承诺，另一方面反查每项实质改动的依据。同一模块或行为连续三次未通过独立实现审查（每次使用新上下文），协调者和实施者就先停下局部修补，对照各轮已核实的问题，重新评估实现路线。共同原因已明确时，不必等到第三次。单个错误直接修；是否换路线看证据。只有证据说明契约本身有问题才修约。[分派、复核和放行](skills/composable-loops/operators/delivery/references/review-coordination.md)。

**测试要能发现真实回归，也要放过等价实现。** 从要求或已证实的对外影响独立推导预期。已有检查能抓到同一回归就复用；若某条断言不保护任何义务，或它保护的行为已被充分覆盖，就删掉；确实会丢失必要覆盖时才替换。实现违反约定就修实现并保留覆盖。模拟输入能演示后果，不能证明上游真的会产生它；合同明确要求的故障处理不必等到事故发生才测。

候选还会变动时，先做结果能改变下一步选择的检查，即使它很贵。不能区分当前选项的昂贵检查留到候选稳定后再做；推迟不等于免做。交付时给出实测值，并写明对应的候选、测量条件和它所支持的决定；尚未解决的取舍要注明由谁决定。必需和风险检查通过后，除非有新改动、失败或具体未决风险，否则就停。缺必需证据不能判通过。[怎样检查改动](skills/composable-loops/operators/delivery/references/check-the-change.md)。

## 技术问题从哪里读

[架构与规模](skills/composable-loops/operators/delivery/references/architecture-and-scale.md)讨论复用、归属和数据表示；[实验](skills/composable-loops/operators/investigation/references/experiments.md)界定对照和测量范围；[性能](skills/composable-loops/operators/performance-optimization/references/performance-mechanisms.md)从瓶颈选机制，再验证整体结果。查论文时，按问题和已有结果选择检索服务，不预设优先级。要判断观测能推出什么，读[假设与推断](skills/composable-loops/operators/investigation/references/inference.md)；要区分旧任务能否发布和谁必须清理，读[异步所有权](skills/composable-loops/operators/delivery/references/async-ownership.md)。需要跨轮、跨中断交接时，读[持续调查与交付](skills/composable-loops/operators/investigation/references/extended-investigation.md)。

## 安装

仓库提供完整的 [skills/composable-loops](skills/composable-loops/SKILL.md)。宿主只注册 `composable-loops` 根目录。也可以保留根入口和公共 `references/`，只复制需要的算子或方法目录，或为缺少的条目显式提供匹配位置。发现目录不等于每条路径都可执行：只保留 Investigation 时仍可做简单观测；当所选方法需要另一本指南时要补齐那份文件，要求独立审查的结论还要能绑定审查者。标为延伸阅读的链接不阻塞普通调用。

## 维护时怎样检查包

作者可以先检查一个新算子的格式。在安装的公共包目录运行下面的命令，参数可以是仓库外的算子目录，也可以是其中的 `SKILL.md`。命令只读取该入口，检查名称、描述、模式、参数和依赖声明，格式错误时给出位置并以非零状态退出。实际绑定与冷交接仍由消费者验证。

```sh
python3 scripts/check_entry.py /path/to/operator
```

两个检查器都需要 Python、PyYAML 和 markdown-it-py。已验证的组合是 Python 3.14.10、PyYAML 6.0.4 和 markdown-it-py 4.2.0。维护者从完整仓库的根目录运行以下命令，检查器用该仓库判断哪些文件因裁剪而省略。

```sh
python3 scripts/check-package.py
python3 scripts/check-package.py --subset
```

第一条核对完整包的入口、签名、本地依赖、链接和标题锚点。第二条只选公共入口和 Investigation，对照简单观测、所选方法及必需审查的不同结果。已将公共入口、公共读物和 Investigation 裁剪到独立目录时，从同一完整仓库运行下列命令，将路径换成实际副本。检查器会列出受缺失依赖阻塞的路径，本地结构损坏时以非零状态退出。外部或动态绑定的可用性由调用者确认。

```sh
python3 scripts/check-package.py --subset --package /path/to/composable-loops
```

副本的目录名须为 `composable-loops`。整包检查要求完整目录，`--subset` 覆盖公共入口加 Investigation 的裁剪方式。对其他自选组合，可逐个检查算子入口，再由消费者验证实际绑定。

整包检查也会列出跨文件逐字重复的正文段落及其行号，便于维护者决定是否合并。此提示保留原有的结构检查退出状态。

具体的 Loop 模式如果由包外提供，检查时用 `--external-loop 'ID#MODE'` 明确指出（可重复）。没有声明时，找不到目标视为错误；声明只说明来源，不验证外部模式是否可用，也不能盖过已知包内目标的损坏。

正文里的本地读物写成普通 Markdown 相对链接，例如 `[说明](notes.md)`。签名的 `needs` 中，同一文件写成 `file:notes.md`。检查器核对解析出的相对链接和声明的相对文件依赖，两者越出检查目录都会报错。外部网页使用完整 URL，调用者提供的读物可通过 `file:$reading` 显式绑定。

## 方法来源

各项工程方法的依据和适用范围见[来源与演变](SOURCES.md)。
