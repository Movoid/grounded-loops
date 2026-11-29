# composable-loops

给出你想取得的结果、起点和不可违反的约束。[公共入口](skills/composable-loops/SKILL.md)教执行者从当前安装发现可调用的过程。只说“用 composable-loops”时，由 `orchestration#outcome` 根据实际观测构造路线：下一步可以在取得上一步结果之后才决定。线性流水线只是其中一种。已有合适的具名模式可以直接调用；即使没有默认编排器，也能使用独立的叶子。

**怎样选：** 要一个观察，先问什么证据能区分两种解释；要一个判断，给出要比较的原始输入和实际产物；要一个新的产物，说明允许的影响与验收标准。多项工作组合时，让编排者说明每一步消费谁的结果，哪些保证只对整个组合成立。小而可逆的任务可以直接完成；重大改动的完整方案与完整候选分别需要独立审查。通过审查不会授予写入或发布权限。

**怎样调用：** 在实际安装中查看 `operators/*/SKILL.md`，按输出选择独立的 `signature.yaml` 中的模式，再读所选 `semantics.md` 与完整 Markdown 过程文件。命名绑定的结构由显式签名消费者检查；语义条件和执行权限由实际负责人判断。缺少可替代的辅助和缺少必要保证不同。包不是固定算子清单；可以加入外部过程，也可在边界内为任务构造新的过程。

一个 Loop 对外是一次调用；执行者不是 Loop 本身。内部可以只有一次判断，也可以有多轮计划、行动和审查。判断是否需要检查的依据是这一步发生偏差的后果：实现完全符合规格，也可能没有满足原始需求。因此要保存原文，比较每一次转换的输入与实际输出。见[设计意图](docs/INTENT.md)与[安装内调用契约](skills/composable-loops/references/call-contract.md)。

## 安装与检查

保留 `skills/composable-loops` 的发布布局、公共入口、references、assets 和 scripts；按需复制算子目录或显式提供包外入口。安装快照自身应位于独立 Git 仓库；签名的本地引用相对于该仓库的明确根目录，不相对于当前 shell 或原始开发仓库。不要用完整仓库替裁剪包暗中补依赖。只读取所选模式和活跃依赖。

当前接口只有一套闭合的 JSON 状态/请求/结果目录，签名则是独立 YAML 文件；附件不会被自动解析成权限或审查结论。`scripts/state.py` 从 stdin 接收结构化 Request，以 stdout 返回结构化 Result。同目录 `check_loop.py` 是同一入口的别名，不接收旧 profile-2 证明森林。显式 `--workspace` 选择可写调用工作区，重复的 `--read-root` 仅扩大实际批准的读取根，不授予写权限。

实际已测依赖为 Python 3.14.10、PyYAML 6.0.4、Linux、Git 2.56.1 与现有 `bwrap`；Git 后端需要 memfd 与原生 prepared ref transaction，不提供绕过隔离的降级。检查器不读取已有 Git 配置内容，不执行钩子、签名、过滤器或网络操作。接收方复验真实文件与精确提交；解析成功不是语义正确、独立审查或发布授权。维护者从仓库根运行：

~~~sh
python3 -B scripts/check-package.py
python3 -B scripts/check-package.py --subset
python3 -B -m unittest discover -s tests
~~~

单个入口可用 `python3 -B skills/composable-loops/scripts/check_entry.py --help` 查看结构检查参数。工作区维护的八个命令为 `workspace.create`、`workspace.init`、`workspace.inspect`、`publish`、`read`、`check`、`ref.read-exact`、`git.diff`。`loopstate.builders` 提供同目录的构造器，自动填充重复的空槽位与显式选定文件的摘要/模式，不猜测业务决定。丢回执后检查同一个操作，不能擅自换序号重做影响。详见[文件接口](skills/composable-loops/references/file-interface.md)。

如何比较架构、测量或推断，由实际选择的方法说明。参见[方法来源](SOURCES.md)。

## 维护与版本边界

当前规格见 openspec/specs/，完整统一目录附录随仓库保留。相关最终 OpenSpec
方案与验收随版本保存；执行 trace、原始 prompts、审查回执和实验工作区仅在本地留存，
不进入新增发布提交。运行维护检查会产生新的 trace，ignore 规则排除这些输出。
恢复旧记录时使用本地恢复清单，不把缺失 trace 解释为新的授权或从未发生。
