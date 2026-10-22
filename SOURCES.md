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

| 原章节经验 | Skill 中的落点 |
| --- | --- |
| 目标、约束、现有架构和基线 | §1 |
| 优先已有实现和库，避免基础设施不断扩张 | §1 |
| 按问题与检索结果选用 Asta、Exa、paper-search，核对原始研究及适用假设 | §2 |
| 真实行为、配置与缓存造成的模型偏差 | §2；model-and-lifecycle |
| 隔离原型、小规模正确性与实际规模验证 | §3 |
| 公平比较、完整流程、预算和统计口径 | §4；experiments |
| 独立复算、保留失败、源码与输出身份 | §4；experiments |
| 新上下文盲审、并行分工、复现和持续修正 | §5；independent-review |
| 复用工程结构，核对测量版与交付版 | §6 |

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
| [有限先验与观测适配:10](/home/MoonVoid/Dev/Agent/workspace/artifacts/ghost-seek-no-feedback/integration-report.md:10) | 有限先验、真实有效负观测及首次正观测交接让现有两目标复用；没有添加新传感器档位，也不把未观测当成零。这里只引用当时的阶段模型，不把旧等待政策推广成通用规则。 |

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
