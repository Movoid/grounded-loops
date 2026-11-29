# 来源与适用边界

本项目把可调用的工作过程、高质量任务先验与程序/语义分层结合。用户原始要求、
已发出和已审查切面、失败与实测结果保留在仓库外的本地 trace；发布仓库不包含
会话 prompts、评审回执或运行目录。当前解释见 [设计意图](docs/INTENT.md)。

## 公开方法来源

以下资料用于形成条件性工程指导，不是本项目的运行时依赖或模型效果实测：

- [Agent Skills specification](https://agentskills.io/specification)：技能入口及按需资源。
- [OpenAI skills](https://developers.openai.com/codex/skills/) 与
  [Anthropic best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：
  精简入口、渐进披露；不从工具可用推导业务授权。
- [Google engineering review standard](https://google.github.io/eng-practices/review/reviewer/standard.html)：
  区分具体缺陷、必要改进与个人偏好。
- [Google SRE troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)：
  证据、可区分的解释和实际系统状态。
- [AWS rollback safety](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/)：
  兼容和恢复依据实际状态/消费者，不只反向修改文件。
- [NASA product validation](https://www.nasa.gov/reference/5-4-product-validation)：
  检查是否满足实际使用目标，而非只满足实现规格。
- [Lean validating proofs](https://lean-lang.org/doc/reference/latest/ValidatingProofs)：
  检查的命题、依赖与可信边界；形式通过不自动保证意图映射。

已采用准则、反例及其边界由安装内同一份
[quality-guidance](skills/composable-loops/references/quality-guidance.md) 持有，
不要求普通调用重复研究或制作来源表。实际效果须按当前任务另行检查，模型赞同、
形式一致和测试全绿都不构成通用效果证明。

## 当前规格与维护见证

- 八项当前规格位于 openspec/specs/；统一目录的完整规范文本在
  [catalog.md](openspec/specs/workspace-state-protocol/catalog.md)，保留原始精确来源和摘要。
- 相关最终 OpenSpec 变更保留方案、设计、验收与完成状态；废弃规划树不再作为现行规范。
- [退役 profile-2 见证](docs/history/profile2/README.md)及 tests/fixtures/state-migration/
  是维护测试所需的固定字节见证，不是恢复旧证明 DSL 的兼容接口。
- 所有当前 runtime 源码和维护测试随仓库发布。原始 trace 不随仓库跟踪，维护测试生成的
  新 trace/fixture 仓库亦由 ignore 规则排除，不能被当作版本化输入。
