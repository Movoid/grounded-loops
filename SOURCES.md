# Sources & Engineering References

The practices in `composable-loops` v2 draw from established engineering and validation standards (adapted as conditional guidance, not universal laws):

- [Agent Skills specification](https://agentskills.io/specification) & [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) — concise entry points and progressive disclosure.
- [Google Engineering Review Standard](https://google.github.io/eng-practices/review/reviewer/standard.html) — distinguishing concrete defects from personal preferences.
- [Google SRE: Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) — discriminating observations, causal hypotheses, and bounded negatives.
- [NASA Product Validation](https://www.nasa.gov/reference/5-4-product-validation/) — validating against actual intended use, not just self-defined specs.
- [AWS Builders' Library: Rollback Safety](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/) — verifying actual system state and irreversible external effects rather than assuming file rollback undoes side effects.
- [arc42 Building Block View](https://docs.arc42.org/section-5) & [YAGNI](https://martinfowler.com/bliki/Yagni.html) — decomposing along real interfaces/dependencies and avoiding speculative machinery.
