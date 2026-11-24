# 来源与迁移记录

## 编写范围

2026-10-21，根据用户要求，将本次会话中新增到
`/home/MoonVoid/Dev/Agent/workspace/AGENTS/AGENTS.md` 的
`Research, Prototyping and Independent Review` 章节迁为独立 Skill，并扩写执行步骤、
判断条件和模板。原文件此前已有的长期规则保持原样，只留下本 Skill 的短入口。

初稿目录及写法参考用户指定的
`/home/MoonVoid/Dev/Agent/custom-skills/computer-use-methodology`：英文正文、中文 README、
来源记录。不复制其桌面操作规则、脚本或许可证。

写作时参考了 [OpenAI skill-creator](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md) 和 [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)：入口精简，细节按需读取，工作流不扩大用户授权。两者都不是运行时依赖。

## 内容对应关系

| 原章节经验 | 当前入口与按需参考 |
| --- | --- |
| 目标、约束、现有架构和基线 | Delivery / Investigation；extended-investigation |
| 优先已有实现和库，避免基础设施不断扩张 | 入口的完整修复与已有资产复用；architecture-and-scale |
| 按问题与检索结果选用 Asta、Exa、paper-search，核对原始研究及适用假设 | Investigation；inference |
| 真实行为、配置与缓存造成的模型偏差 | inference；async-ownership |
| 隔离原型、小规模正确性与实际规模验证 | architecture-and-scale；experiments |
| 公平比较、完整流程、预算和统计口径 | experiments |
| 独立复算、保留失败、源码与输出身份 | experiments；extended-investigation |
| 新上下文盲审、并行分工、复现和持续修正 | Spec Review、Implementation Review；review-coordination |
| 复用工程结构，核对测量版与交付版 | 入口的集成检查；experiments |

## 项目经验的证据入口

以下是本地项目历史资料，记录经验形成的上下文。它们不随 Skill 分发，Skill 使用时无需
访问这些路径。移植到其他环境时，按当前项目建立自己的证据。

- `/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-asr/report.md`：论文方法的实际
  适配、训练与评估分离、完整流程比较、独立复核和交付源码身份。移动成本改善伴随探测
  次数增加；报告保留退步，限定理想反馈和合成场景的解释范围。
- `/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-accuracy-2.0.4/report.md`：候选
  方案筛选及计数、移动、规划成本之间的取舍，支撑分开判断优化目标及拒绝无稳定收益方案。
- `/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-optimization-2.0.4/`：热点调查、
  几何缓存、完整流程回放和分阶段测量。内部加速改变有限预算内完成的搜索，实际策略质量
  仍需重新比较。
- `/home/MoonVoid/Dev/Agent/workspace/praying-skeleton-locator/AGENTS.md`：该项目的实现
  约束与历史回归，包括取消、资源所有权、完整结果发布以及游戏实测由用户执行。

## 本轮补充的非显然经验

以下按历史报告自身的行号记录；报告引用的生产源码行号属于对应历史快照。
独立 agent 先找遗漏，主 agent 再阅读关键原始段落，选择可迁移的判断规则。

| 证据入口 | 补充的方法与边界 |
| --- | --- |
| `artifacts/ghost-seek-optimization-2.0.4/blind-review/report.md:14` | 超时保留结果还不够：未完成的检查不得记作已尝试；需要验证中断后的可重试性。 |
| `artifacts/ghost-seek-asr/review/timeout-fix-confirmation.md:3` | 只为后续重试而淘汰缓存时，先确认仍有重试时间，避免过期请求破坏其他模式的可用结果。 |
| `artifacts/ghost-seek-accuracy-2.0.4/continuation/report.md:110` | 全问题可行不保证抽样动作覆盖成功；512² 样本中未覆盖质量达 31.0600%／33.5933%，不能删除这些质量来制造有限值。 |
| `artifacts/ghost-seek-accuracy-2.0.4/continuation/report.md:60` | 候选连同权重重排保留同一物理问题，却改变近似评分；使用保持语义的变换检验表示依赖。变化本身不自动证明缺陷。 |
| `artifacts/ghost-seek-asrn/report.md:47` | 噪声独立性取决于选取的隐状态；遗漏共同原因可能制造相关性。完整配置反馈确定，但状态表示规模另需验证。 |
| `artifacts/ghost-seek-asrn/report.md:99` | 保守兼容集合不自动构成概率后验；改变过滤后还要重新推导评分和互斥分桶。 |
| `artifacts/ghost-seek-local-observability/review.md:36` | 用实际反馈向量区分可辨识性、病态、全局歧义与成功条件，避免套用未成立的精确测距假设。 |
| `praying-skeleton-locator/docs/architecture.md:92` | 保留可能目标与批准可执行动作需要不同强度的证据；未知不能共用一个 Boolean 排除。 |
| `praying-skeleton-locator/docs/architecture.md:134` | 完成通知的队列寿命必须跨过断线／上下文销毁；清理后完成、单一任务所有权、迟到消息身份及语义优先级需要联合验证。 |

表中相对路径以 `/home/MoonVoid/Dev/Agent/workspace/` 为根，仅用于本次来源追踪。
Skill 的参考文件不依赖这些本地项目资料，也不要求未来任务套用其领域规则或参数。

项目研究所使用的原始论文包括 *Adaptive Submodular Ranking and Routing*：
https://arxiv.org/abs/1606.01530 。论文属于项目算法证据；本 Skill 不宣称任何方法在所有
任务上更优，也不把该项目的算法保证推广为通用工程保证。

## 检索方法

按用户补充，论文搜索不预设 Asta、Exa 或其他服务的优先级。工具选择依据当前问题与返回证据，
遇到无进展的路径就换方法；本次没有进行检索服务的效果排名。

## 2026-10-22：架构与规模修订

用户已将仓库移至 `/home/MoonVoid/Dev/Agent/custom-skills/evidence-driven-engineering`。
本次只修改该源码仓库和旧 AGENTS 的加载路径，没有执行全局安装或修改模型设置。

| 可复查的经验来源 | 提炼的方法及限制 |
| --- | --- |
| [L5 全量候选统计:67](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-l5-area/report.md:67) | 6,442,390 字节的分块压缩快照揭示表示空间，但不包含完整在线动作、索引、更新和时效核验；先核算可信规模的表示成本。 |
| [3.0.0 结构与实图:15](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-storage-3.0.0/report.md:15) | 原始地形、局部工作集、派生缓存与推理集合分工；固定半径512保留堆118.07→约8MiB，冷准备4456.25→10724.09ms。常驻收益与冷成本分别判断。 |
| [3.0.0 完整执行:54](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-storage-3.0.0/report.md:54) | 表示改进后仍需看后续过滤与执行质量；8个固定闭环全成功，存在小场景探测与移动取舍，不构成总体期望收益证明。 |
| [缓存加载对照](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-l5-area/cache-loading/report.md) | 首次构建、已有工件加载与每次验证分开计量；预计算文件解码不是原始构建工作的同口径加速。 |
| [3.1.0 数据库工作流:74](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-section-scale/report.md:74) | 合理的键顺序、真实批量事务及完整调用组合决定选型；当前混合工作流的 SQLite/DuckDB 数据不产生通用数据库排名。 |
| [四个交错访问窗口:119](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-section-scale/report.md:119) | 从真实遍历推导有界工作集，512次逻辑请求中SELECT256→8；保留五键替换及资源开销，没有通用四窗口规则。 |
| [有限先验与观测适配（归档入口）](/home/MoonVoid/Dev/Agent/workspace/artifacts/praying-skeleton-locator-assets/README.md#历史与清理记录)；归档成员 `ghost-seek-no-feedback/integration-report.md:10` | 有限先验、真实有效负观测及首次正观测交接让现有两目标复用；没有添加新传感器档位，也不把未观测当成零。这里只引用当时的阶段模型，不把旧等待政策推广成通用规则。 |

正文采用这些证据支持的决策过程，强调提前识别表示成本对能力边界的影响。引用数字各自
保留磁盘、常驻内存、峰值与计时口径，单次游戏成功作为使用反馈记录。

同日用户报告3.1.0大范围实机准备缓慢；只读日志诊断见
[实机准备延迟](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-runtime-3.1.0-20261022/diagnosis.md)。
约79.2%派生缓存命中的轮次仍经过约699秒才完成地形；来源取得、分类与校验仍发生。
该证据支持架构参考中冷构建、暖复用、来源校验及完整管线分开计量的既有要求，没有锁定
单一瓶颈，也没有把用户报告的SQLite增长速率当成设备吞吐测量。未操作游戏或数据库。

## 2026-10-23：长程 Loop、性能方法与可复用资产

用户要求 agent 主动构建高质量的迭代路径，自行选择下一项实验并持续推进到有证据的停止点；
同时回看整个任务，不局限于 SIMD 和并行化。资产复用前置到首次生成中间产物时，而非只做事后整理。
本轮仍只修改源码仓库，不安装 Skill、不改模型或用户游戏配置，不继续优化 mod。

| 已回看的工程证据 | 通用方法和适用边界 |
| --- | --- |
| `artifacts/ghost-seek-terrain-loop/report.md`、`artifacts/ghost-seek-terrain-bulk/report.md` | 根据当前瓶颈主动排实验，逐轮验证、审查、集成、再测；保留失败与暖缓存退步，停止不是证明全局最优。 |
| `artifacts/ghost-seek-terrain-profile-3.1.2/live-capture-report.md`、`artifacts/ghost-seek-terrain-profile-3.1.4/analysis.json` | 用真实任务校准代理测量；嵌套计时不能相加，JFR 样本不是精确 CPU 占比，统计分配权重不是保留堆。 |
| `artifacts/ghost-seek-terrain-latency-3.1.2/report.md`、`artifacts/ghost-seek-terrain-latency-3.1.3/report.md` | 先减少重复获取、分类、分配；新鲜输入的精确复用不等于跳过来源验证；最末元素变化纳入不利场景。 |
| `artifacts/ghost-seek-terrain-simd/review-reconciliation.md`、`artifacts/ghost-seek-terrain-bulk/review-reconciliation.md` | 公开 bulk API、可选 JIT intrinsic、SWAR 和已观测指令分开；用完整邻接覆盖、双段分界及逐通道穷举验证，而非只测几个改动元素。 |
| `artifacts/ghost-seek-terrain-bulk/full-v1/results.json`、`artifacts/ghost-seek-terrain-bulk/warm-v1/results.json` | 内核跟完整流水线分开；限制一次有明确问题的后续测量，保留暖读退步，不能反复试到胜出。 |
| `artifacts/ghost-seek-terrain-parallel/stop-receipt.md` | 夹具初始化超时不产生并行扩展性结论；定位失败阶段后区分暂停方案与技术失败，没有编造成功并行化经验。 |
| `artifacts/ghost-seek-terrain-loop/cache-review-reconciliation.md` | 代理审查的算术、前提和资源推导需复核；主文件上限／缓存设置不等于全部日志、原生或瞬时内存上限。 |
| `artifacts/ghost-seek-memory-3.1.1/report.md` | 配置上限、入场额度、实际所有权和可新增空间分开；保护性拒绝不证明真实 OOM，不能重复收取已占用内存。 |
| `artifacts/praying-skeleton-locator-assets/README.md`、`artifacts/praying-skeleton-locator-assets/assets.json`、清理 receipts | 设计规范化输入、夹具、驱动、快照和结果的复用契约；保留原始资产及失败知识，派生缓存经授权和清单核验后清理。 |
| `artifacts/ghost-seek-section-scale/optimization/comparison/execution-profile-note.md` | 性能工具的默认采集可能包含越界元数据；先检查必要事件和数据边界，原始排除与返工仍留在分母。 |

相对路径仍以 `/home/MoonVoid/Dev/Agent/workspace/` 为根。它们用于溯源，分发后的 Skill 不依赖本地项目。
从源头设计资产契约是对上述实际反复复用与后期清理成本的前瞻性归纳，不声称原项目一开始就完整执行了它。
标准库机制另参考 OpenJDK 21u `ArraysSupport` 和 JEP 448：
https://github.com/openjdk/jdk21u/blob/master/src/java.base/share/classes/jdk/internal/util/ArraysSupport.java 、
https://openjdk.org/jeps/448 。有公开回退不等于所有平台性能已验证；窄化跨平台范围必须取得用户授权。

## 工作流与写作依据

[OpenAI Skill 指南](https://developers.openai.com/codex/skills/)、[Anthropic 编写最佳实践](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)和 [Agent Skills 规范](https://agentskills.io/specification)用于核对入口描述、目录结构和按需加载。[Ponytail Skill](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md)提供了沿完整调用链检查、优先复用现有机制的参考。

| 历史依据 | 当前归属 |
| --- | --- |
| `33fdc44` 入口「Define the decision and inspect existing mechanisms」：公开 API、维护成本、许可证与自建门槛 | [架构与规模](skills/composable-loops/operators/delivery/references/architecture-and-scale.md#look-for-a-maintained-mechanism-before-building-another) |
| `33fdc44` 入口「Investigate established methods and actual assumptions」：研究适用性、保证前提、追踪实况分歧 | [保证与推断](skills/composable-loops/operators/investigation/references/inference.md#check-applicability-and-trace-real-discrepancies) |
| 归档初稿「Prototype the smallest meaningful adaptation」：独立比较可能影响结果的因素 | [实验](skills/composable-loops/operators/investigation/references/experiments.md#declare-the-comparison-before-seeing-its-result) |
| `7b3bd25` 入口「Integrate without losing completed work or evidence」：核对评估版与实际交付工件 | [长程迭代](skills/composable-loops/operators/delivery/references/iterative-delivery.md#verify-the-deliverable-and-decide-when-to-stop) |
| 用户补充：全新上下文、可达触发证据、定向复核和全新终验分开 | [入口验收门槛](skills/composable-loops/operators/delivery/SKILL.md)与[盲审参考](skills/composable-loops/operators/delivery/references/review-coordination.md) |

首轮全新审查指出，入口将门槛写成「复杂改动」，导致影响发布等重大决策的只读分析可以绕过审查。
修订后，入口、实验参考与停止条件均覆盖复杂工程任务的实质结果，不以是否修改代码划界。
第二轮指出，有些规则虽然在参考文件中，但按需阅读时缺少入口。README 的技术阅读指引链接到架构指南，其中涵盖新增机制前的复用检查，
并将上游 API、服务与论文的外部保证纳入明确的适用性检查。

## PSL 维护经验再提取

对照 `AGENTS.md`、`docs/maintenance.md`、`docs/architecture.md` 和相关提交的实现与测试，
将能跨项目使用的判断规则并入已有参考，不复制模组专用阈值或工具命令。

| PSL 历史依据 | 当前归属 |
| --- | --- |
| `834c71b` 将分页与行选择统一到 `RecordView`；维护文档要求合并等价状态与退出路径，并沿配置入口核对运行时行为 | [状态与触发](skills/composable-loops/operators/delivery/references/async-ownership.md#consolidate-state-and-trigger-work-on-change) |
| `494ead8` 用既有块索引限制清理范围，保留精确匹配；`554cdb2` 让草稿解析随输入变化，保留有明确用途的轮询 | [状态与触发](skills/composable-loops/operators/delivery/references/async-ownership.md#consolidate-state-and-trigger-work-on-change) |
| `554cdb2` 将 `afterCompletion.run()` 放进 `finally`，避免任务结束日志异常吞掉续接 | [所有权与完成](skills/composable-loops/operators/delivery/references/async-ownership.md#verify-ownership-completion-and-semantic-priority) |
| `c8cba8e` 保留可选算法，用轮次固定算法身份；切换重置不兼容轮次，但不抹掉旧任务的清理责任 | [状态与触发](skills/composable-loops/operators/delivery/references/async-ownership.md#consolidate-state-and-trigger-work-on-change) |
| `4febe40` 缩小包间接口并检查导入与可见性；`96af499` 的维护说明区分静态检查与隐式入口核对 | [边界与归属](skills/composable-loops/operators/delivery/references/architecture-and-scale.md#make-boundaries-reflect-ownership) |
| `0bd8400` 在预计超额时压实两个仍在构建的集合，再按原额度检查，不减少合法成员 | [预算与归属](skills/composable-loops/operators/delivery/references/architecture-and-scale.md#keep-resource-budgets-consistent-with-ownership) |

这里的证据支持具体维护做法，不构成实际帧率提升的测量。
