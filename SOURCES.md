# 来源与迁移记录

## 编写范围

2026-10-21，根据用户要求，将本次会话中新增到
`/home/MoonVoid/Dev/Agent/workspace/AGENTS/AGENTS.md` 的
`Research, Prototyping and Independent Review` 章节迁为独立 Skill，并扩写执行步骤、
判断条件、模板和评审题。原文件此前已有的长期规则保持原样，只留下本 Skill 的短入口。

初稿目录及写法参考用户指定的
`/home/MoonVoid/Dev/Agent/custom-skills/computer-use-methodology`：英文正文、中文 README、
来源记录及给定状态评审题。不复制其桌面操作规则、脚本或许可证。

本轮继续按用户要求参考两份原始文档，于 2026-10-21 阅读，链接指向当时的可变 `main`：

- [OpenAI skill-creator](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md)：精简默认上下文、按需披露细节、授权范围不扩张，以及独立 forward-testing。给执行者真实任务、Skill 和必要原始材料，避免泄露作者结论。
- [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)：`evals/evals.json`、旧版／修订版任务对照、检查实际产物及匿名比较。另阅读其 `agents/grader.md`、`agents/comparator.md` 和 `references/schemas.md`。

这些文档作为写作与验证方法的参考，不是本仓库运行时依赖。本轮使用当前 harness 的 agent，
没有下载或执行外部脚本、安装 Claude CLI、启动评审网页或进行自动描述优化。
两种来源并非完全相同：本 Skill 采用清晰、有边界的触发描述，不复制过度扩张触发范围的建议；
评估保留本地报告和产物，缺失的 token／耗时数据不补造。

## 内容对应关系

| 原章节经验 | 当前入口与按需参考 |
| --- | --- |
| 目标、约束、现有架构和基线 | 入口的工作 Loop；long-horizon-loops |
| 优先已有实现和库，避免基础设施不断扩张 | 入口的完整修复与已有资产复用；architecture-and-scale |
| 按问题与检索结果选用 Asta、Exa、paper-search，核对原始研究及适用假设 | 入口的疑点选择；model-and-lifecycle |
| 真实行为、配置与缓存造成的模型偏差 | model-and-lifecycle |
| 隔离原型、小规模正确性与实际规模验证 | architecture-and-scale；experiments |
| 公平比较、完整流程、预算和统计口径 | experiments |
| 独立复算、保留失败、源码与输出身份 | experiments；long-horizon-loops |
| 新上下文盲审、并行分工、复现和持续修正 | independent-review |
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

## 验证状态

正文、参考文件和评估材料为本次编写。原始情境题保留为理解检查；实际任务独立执行和
验证结果另见 [evals/REPORT.md](evals/REPORT.md)。源项目回归不等于 Skill 效果评估，
小样本对照也不等于对所有工程任务或所有模型的收益证明。

按用户补充，论文搜索不预设 Asta、Exa 或其他服务的优先级。工具选择依据当前问题与返回证据，
遇到无进展的路径就换方法；本次没有进行检索服务的效果排名。

用户曾授权 2026-10-21 那轮 Skill 评估追加 `DeepSeek/deepseek-flash`。该模型只处理仓库内的合成任务，
不访问 mod 资料，不参与 mod 开发；结果与默认 agent 分组记录。此授权不进入通用 Skill，
不修改后续开发的模型配置或长期权限。

实际使用还暴露了终态发布保护与完成清理混淆，以及评分器把未规定政策当成契约的问题。
因此生命周期参考补充了分开验证的说明，评分材料标注额外假设；原始失败和独立盲审结论
均保留。澄清后的同题重跑只作为定向回归，不能当作新的独立确认。

## 2026-10-22：架构与规模修订

用户已将仓库移至 `/home/MoonVoid/Dev/Agent/custom-skills/evidence-driven-engineering`。
本次只修改该源码仓库和旧 AGENTS 的加载路径，没有执行全局安装或修改模型设置。
再次完整阅读上列 OpenAI／Anthropic 可变 `main` 文档：精简入口、条件读取、风险匹配和
按用户要求调整验证规模。没有运行其外部脚本。本次未复用旧 Flash 单次授权。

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
保留磁盘、常驻内存、峰值与计时口径，单次游戏成功作为使用反馈记录。历史评估输入和旧结果保留，
本次的轻量检查、停止的重评估准备及其局限见 [修订记录](evals/ARCHITECTURE_REPORT.md)。

## 2026-10-22：随后授权的小样本工程对照

用户重新授权使用指定 `DeepSeek/deepseek-flash`，每任务执行一至两次。本轮取两个合成任务，
每任务分别提供旧版与修订版各一次，共四次执行和一次匿名文字审查。没有把旧轮次的授权
自动延续，也没有用于 mod 开发。完整范围、原始结果、补充上限复现和审查处置见
[工程对照记录](evals/FLASH_ARCHITECTURE_REPORT.md)。未测得总体或因果收益，没有发现需要
继续改写 Skill 的通用缺口，故只补充验证记录。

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

本轮新建两个轻量合成任务，指定 `DeepSeek/deepseek-flash` 各执行有／无 Skill 一次，共四次；
另做独立契约检查和匿名产物审查。它们是受作者设计影响的开发评估，不代表未知任务分布，
不能证明近乎无限迭代、长期可靠性或总体模型排名。冻结协议与输入位于
`artifacts/evidence-driven-engineering-evaluation/iteration-5-loop/`，结果与实际指令迭代见
[长程 Loop 记录](evals/LONG_HORIZON_REPORT.md)。随后按用户指定，以
`Conpera-GPT/gpt-5.6-luna` 和冻结 v3 指令复用相同任务、检查器及驱动，再执行四次任务，
单独记录在 [Luna 追加批次](evals/LUNA_LONG_HORIZON_REPORT.md)；两批指令快照不同，不合并
为模型比较。两批均保留混合结果，没有通过反复改规则或补跑来制造总体优胜。

用户随后强调 Skill 应保留原有能力、争取多数任务收益，并提醒大规模初始化的能力边界
可能比小规模吞吐更重要。最终 v4 因此澄清按需使用、直接解题与预先声明的规模／资源／
延迟取舍；没有为已有失利假设未测收益，也没有追加工程执行。静态覆盖检查不证明模型
效果。当时的v4快照入口172行／12519UTF-8字节，六个参考按条件加载；历史七文件合计60982字节。
后续 v8 的历史评估快照入口为66行／4694 UTF-8 字节，七文件合计51314字节。

## 2026-10-23：困难任务与目的导向的候选修订

后续仅以用户指定的 `Conpera-GPT/gpt-5.6-luna` 做模型对照。候选入口按用户要求精简，
将流程作为服务于结果和证据的可选决策工具；明确区分自选方法失败与技术假设失败。
困难开发题借鉴模组的所有权、缓存、测量及规模交互，采用独立检查和保留原始失败的协议。
本轮仍未证明多数任务收益；开发题不能代替新任务确认，详细状态记录在评估报告中。

同日按用户建议阅读 [Ponytail Skill](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md)
及其 [2026-10-07 基准报告](https://github.com/DietrichGebert/ponytail/blob/main/benchmarks/results/2026-10-07-agentic.md)，
均为当日可变 `main`，未安装或执行外部内容。借鉴完整调用链、最小完整改动和复用既有机制，
并以本地失败后残留状态被后续提交的反例提出候选改进。该项目报告的成本与代码量收益
不等于多数任务正确性提高，也没有复现或转移为本 Skill 的效果结论。

## 一手写作指南复核

2026-10-23，按用户要求先暂停新题，复核当前 [OpenAI skill-creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md)、[OpenAI Skill 指南](https://developers.openai.com/codex/skills/)、[Anthropic 编写最佳实践](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)、[Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)、[Agent Skills 规范](https://agentskills.io/specification)及 [OpenAI eval-skills](https://developers.openai.com/blog/eval-skills)。链接是当日可变网页／主分支；提取文本、哈希及逐项判断保存在 `artifacts/evidence-driven-engineering-evaluation/iteration-7-luna/authoring-research/`，未安装或执行外部脚本。

本次重点是专注一个工作目标、只补非显然的知识／机制、按风险给自由度、解释目的及按需加载。入口行数符合建议不等于效果成立，Codex／Claude 指南也不证明对 Luna 的收益。实际读取轨迹与 token 数据缺失，不将退步归因于未经验证的上下文负担。

随后冻结v8的66行入口与六份参考，完成已知题诊断、新题确认、同一项目的两阶段接续及第三阶段
大规模重复查询优化。结果有局部回归资产优势、平局及混合计时，没有证明多数任务收益。
提交 `6117355` 收拢为这套实际测试包，保留各候选身份和原失败，不宣称精简导致改善或效果已达标。
逐轮证据与暂停边界见 [当前记录](evals/CONTINUOUS_REPORT.md)；本机 iteration11/report.md、summary.json
保留第三阶段完整口径。没有修改或继续优化源模组，也未增加外部工具权限。

## 历史覆盖复核与盲审门槛

以 `6117355` 为基线，对照 Git 中历次指令改动、首次 Git 提交前的归档初稿，以及后续冻结的实验版本。
本机档案在 `artifacts/evidence-driven-engineering-evaluation/` 下，原始入口见
`iteration-1/old-skill/SKILL.md`，最后一次精简前后的入口分别见
`iteration-7-luna/instructions/v7/SKILL.md` 和 `iteration-8-luna/instructions/v8/SKILL.md`。
保留已转移至参考文件的工作流、资产复用、公平比较及生命周期保护；不恢复固定阶段、模板或工具优先级。
恢复或补强的决策规则如下：

| 历史依据 | 当前归属 |
| --- | --- |
| `33fdc44` 入口「Define the decision and inspect existing mechanisms」：公开 API、维护成本、许可证与自建门槛 | [架构与规模](skills/evidence-driven-engineering/references/architecture-and-scale.md#look-for-a-maintained-mechanism-before-building-another) |
| `33fdc44` 入口「Investigate established methods and actual assumptions」：研究适用性、保证前提、追踪实况分歧 | [模型与生命周期](skills/evidence-driven-engineering/references/model-and-lifecycle.md#check-applicability-and-trace-real-discrepancies) |
| 归档初稿「Prototype the smallest meaningful adaptation」：独立比较可能影响结果的因素 | [实验](skills/evidence-driven-engineering/references/experiments.md#declare-the-comparison-before-seeing-its-result) |
| `7b3bd25` 入口「Integrate without losing completed work or evidence」：核对评估版与实际交付工件 | [长程迭代](skills/evidence-driven-engineering/references/long-horizon-loops.md#verify-the-deliverable-and-decide-when-to-stop) |
| 用户补充：全新上下文、可达触发证据、定向复核和全新终验分开 | [入口验收门槛](skills/evidence-driven-engineering/SKILL.md#challenge-complex-work-before-accepting-it)与[盲审参考](skills/evidence-driven-engineering/references/independent-review.md) |

首轮全新审查指出，入口将门槛写成「复杂改动」，导致影响发布等重大决策的只读分析可以绕过审查。
修订后，入口、实验参考与停止条件均覆盖复杂工程任务的实质结果，不以是否修改代码划界。
第二轮指出，有些规则虽然在参考文件中，但按需阅读时缺少入口。现已从主入口直接指向新增机制前的复用检查，
并将上游 API、服务与论文的外部保证纳入明确的适用性检查。
这里验证的是规则覆盖和一致性，不将历史评估结果转移到新版本，也不宣称此次修订提高了模型表现。

## PSL 维护经验再提取

对照 `AGENTS.md`、`docs/maintenance.md`、`docs/architecture.md` 和相关提交的实现与测试，
将能跨项目使用的判断规则并入已有参考，不复制模组专用阈值或工具命令。

| PSL 历史依据 | 当前归属 |
| --- | --- |
| `834c71b` 将分页与行选择统一到 `RecordView`；维护文档要求合并等价状态与退出路径，并沿配置入口核对运行时行为 | [状态与触发](skills/evidence-driven-engineering/references/model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change) |
| `494ead8` 用既有块索引限制清理范围，保留精确匹配；`554cdb2` 让草稿解析随输入变化，保留有明确用途的轮询 | [状态与触发](skills/evidence-driven-engineering/references/model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change) |
| `554cdb2` 将 `afterCompletion.run()` 放进 `finally`，避免任务结束日志异常吞掉续接 | [所有权与完成](skills/evidence-driven-engineering/references/model-and-lifecycle.md#verify-ownership-completion-and-semantic-priority) |
| `c8cba8e` 保留可选算法，用轮次固定算法身份；切换重置不兼容轮次，但不抹掉旧任务的清理责任 | [状态与触发](skills/evidence-driven-engineering/references/model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change) |
| `4febe40` 缩小包间接口并检查导入与可见性；`96af499` 的维护说明区分静态检查与隐式入口核对 | [边界与归属](skills/evidence-driven-engineering/references/architecture-and-scale.md#make-boundaries-reflect-ownership) |
| `0bd8400` 在预计超额时压实两个仍在构建的集合，再按原额度检查，不减少合法成员 | [预算与归属](skills/evidence-driven-engineering/references/architecture-and-scale.md#keep-resource-budgets-consistent-with-ownership) |

这里的证据支持具体维护做法，不构成实际帧率提升或 Skill 效果的测量。
