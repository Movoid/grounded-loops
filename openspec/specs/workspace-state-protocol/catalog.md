# ONE unified catalog candidate — S1 增量 Plan，未采用

## 0. 地位、证据、唯一责任

- 仅同一 S1 调查/Plan；不是 gate、freeze、产品实现或发布。`17d81aab6568662a35e5b236dc5c911caa4c5be7`、`0feb734f9fe13d2927089e640e8666ed1bca6a64` 均保留 exact Git 历史。**当前完整附件是 draft-2，不与旧 grammar 并存**：F1 修复把实际 DIRECT issue 的事实登记/占位与 mandatory commission 资格分开；issue-time cut 仍禁用，惰性 Input/显式 binding/materialization 保留。旧已 judged 原文不回写。
- 本层选择已作出，无 A/B 或未指派 crosscut：**S1 是下列 catalog、字段、枚举、角色、join、转移、transport 唯一 owner**；S4 是独立 signature/type/value/binding 消费算法责任者，S5 是显式记账语义责任者，S6 是实际输入决定/委托语义责任者，S7 是实际 Git/路径/发布后端责任者。它们消费同一声明，不各发 wire。父级仍须审议本候选，不能据此视为联合采纳。
- 完整直接读取的精确新增证据（下列行号是各指定 commit 的原文）：

| 快照与文件 | 接入/明确改动 |
|---|---|
| S4 `659bb33cfa59ebcf22c76b179a86a3ecca0fbaf9`，`/home/MoonVoid/Dev/Agent/workspace/composable-loops-interface-research/openspec/changes/research-operator-interface/joint-binding-candidate.md:13–85,108–120` | 唯一 Ref；显式 signature/type.schema/data.json；精确 producer/export/subject；JIT；单 builder/bulk。采用其 joins，统一字段由本文给定；不保留 policy_refs。 |
| S6 `2c92384acf2d55cbfe8635d6f3c81fa381335642`，`/home/MoonVoid/Dev/Agent/workspace/composable-loops-input-authority-research/openspec/changes/research-input-authority-boundary/joint-input-candidate.md:15–75,93–97` | request≠accept、base/revision/disposition/ack/barrier、terminal、重投。按本次父级约束改为 lazy；delegated registrant 可登记决定；reject/defer 不要求 executor owning boundary；多次接受保留全部 barrier。 |
| S7 `88dea04122f749d08385b95fd11388a072b60070`，`/home/MoonVoid/Dev/Agent/workspace/composable-loops-git-workspace-research/research/git-workspace/automation-interface.md:5–11,27–60` | 单 transport、精确读取、unsigned named-files CAS、unknown/丢回执、return→commit→通知。下文唯一 envelope 替换其建议 envelope，不加 Git 外层。 |
| 本路旧对读 S5 证据锚（不重新读私有 sibling） | `/home/MoonVoid/Dev/Agent/workspace/composable-loops-protocol-research/openspec/changes/research-state-only-protocol/joint-catalog-candidate.md:11–16,98–133` 记录已读 S5 精确来源；本次父级明确约束覆盖其中 early issue/issue-time cut。 |

- [x] 读取三份指定全文；[x] 给唯一完整声明/消费表；[x] 有限纯逻辑实验；[x] 保留历史/普通报告。unsigned containing commit 随交回通知；执行证据在普通报告及 experiment-output，不生成 validation YAML。
- 语义材料是 opaque bytes；无 embedding/LLM、保证/授权/判词 decoder。`schema 成功 ≠ authority`，显式操作仅可追责登记，不是真实事实认证。Chrome 禁止，未检查/操作；无 delegation/global context/其他 workspace 写入。
- F1 作者反馈新来源及精确修复/实验复现见 `f1-source-repair.md`：whole review `77fa53c51c7a190b549ba32deb3023402014e47d`、parent `673611157421d9e2558056ed3129d09168d5bf06` 的指定全文均直接读取；不作为新 reviewer 初审材料或本路 gate。

## 1. 唯一物理 Ref 与包含快照

以下 TS 为唯一逻辑声明附件，不是生产 schema。解码后的 catalog object exact，所有键必填，null/[] 不能省键；未知字段/enum、显式重复键和不满足声明类型的转换拒绝。**编码按显式 receivingrole 分界，不对所有文件施加 JSON-only 或 YAML merge/alias 禁令**：

| 明确角色 | 文件编码与解析边界 |
|---|---|
| state.* / stdin Request / stdout Result | UTF-8 JSON；拒绝重复键/非有限数，不读 YAML，不以扩展名或正文探测其他 parser。 |
| signature | **单独 YAML 文件**，不是 JSON-only，也不嵌回 Markdown。安全、有限、无循环的数据 aliases/anchors 与合法 merge 保留；显式 key 优先于继承 key，merge sequence 中较早 mapping 优先。先逐原 mapping 拒绝显式重复键（含 alias/merge 源），再 merge 展开，最后按第 3 节 exact grammar 检查；继承 key 的合法覆盖不是显式重复。允许对应安全数据类型，不执行自定义对象/tag；decimal 保留原精度，非有限值拒绝。 |
| type.schema | 独立 UTF-8 JSON StructuralTypes，仅显式 Type.ref/definition 或 role=type.schema 的 check 才调用 structural checker；不是 signature YAML 的自动延伸，不执行任意 schema 关键字/外部 decoder。 |
| data.json | 明确 JSON value；重复键拒绝，number 按 exact decimal/rational，不经 binary float 舍入。只由显式 value consumer 解析。 |
| attachment | opaque bytes；Markdown/其他格式仍由 Agent 阅读，state/signature/type checker 不探测正文。 |

signature YAML 的独立文件/显式覆盖/重复键/decimal 边界依据 `/home/MoonVoid/Dev/Agent/workspace/2026-11-28_03-31-14_input.md:3`、`skills/composable-loops/scripts/check_entry.py:26–68`、`tests/test_checkers.py:43–55`。merge sequence 的早项优先是本候选采用的 [merge-key profile（2005-01-18 Working Draft）](https://yaml.org/type/merge.html) 明确规则，不冒称所有 YAML 版本核心规则。**实测旧 Loader 存在差异**：当前 PyYAML 6.0.4 把 `value: {<<: [{out: first}, {out: second}]}` 解为 `out: second`；同一旧 helper 仍保留显式 key 覆盖、嵌套 alias、显式重复拒绝与 exact decimal。此差异作为 signature 消费者的下游 hold，不能声称既有 parser 已符合新文件/全部解析约定；本轮不修 parser。后续 `check` 按 role 选择此表，transport 为 JSON 不改变被引用 signature 的 YAML 编码。

```ts
type Catalog = "loop-state/unified-draft-2"; // F1 修订研究 token；旧 token 拒绝，不混用两版 grammar
type Id = string; // ASCII [A-Za-z0-9][A-Za-z0-9._-]*；Name 同词法，开放值，不是 registry
type Name = Id;
type Nat = number; // exact nonnegative integer，非 bool
type Workspace = string; // 非根 canonical absolute POSIX path；另验真实允许 root
type FullCommit = string; // lowercase 40/64 hex；另验 repo object format/commit
type Member = string; // normalized relative POSIX regular-file member
type Role = "state.index" | "state.call" | "state.return" | "state.operation"
          | "state.input" | "state.binding" | "state.materialization"
          | "signature" | "type.schema" | "data.json" | "attachment";
type Ref = {workspace: Workspace|null; fullcommit: FullCommit|null; member: Member; receivingrole: Role};
// R<role> 只是 Ref 的 receivingrole refinement，绝不是另一传输形状。
// LocalRef: 两坐标均 null；SnapshotRef: 两坐标均非 null；partial-null 非法。
type Attachment = {role: "source"|"assignment"|"plan"|"procedure"|"report"|"evidence"|"handoff"; ref: R<"attachment">};
type Event = {operation: R<"state.operation">; item: Id}; // 选已解码 Operation 内 item，不是另一文件 locator
type Cut = {series: Id; upto: Nat};
```

1. LocalRef **仅**继承读该 Ref 所在文件的已选 immutable `(workspace,fullcommit)`，不继承接收者/live HEAD。读取后先归一为 SnapshotRef 再比较身份。Member 拒绝空/绝对/空段/`.`/`..`/反斜线/冒号/NUL/`.git`；S7 另外验 root、commit/tree regular blob、无 symlink/gitlink/越界/静默 fetch。词法无权替代这些检查。
2. **后来的 Index 携带历史 refs 时，必须 pin 到其原 publication fullcommit**。不把旧 LocalRef 原样复制到新 Index。新 Input/Binding/Operation 中携带的旧 refs 也先在旧所属文件归一再写；只有本次新 member 间的引用用 LocalRef。旧 immutable member 本身不改写，其内部 LocalRef 的上下文随该 member 的 pinned Ref 保留。
3. 不能把历史 machine member 的原 bytes 复制到新 commit 后，谎称仍是同一个逻辑记录。canonical state.index 快照须验证第 7 节 publication 的实际 Git parent/成员约束；随便在后来 commit 读同路径 Index 不构成有效新 publication。外部普通工件 commit 可作 attachment/value 来源，不必是 state publication。
4. Ref.identity 含 workspace/commit/member/role，不是 bytes 等价。普通缓存是物理副本，不换 logical Ref。业务 data 里只有显式 export file-pointer 槽按 Ref 解码；其他看似 Ref 的值仍普通数据。

## 2. 固定记录全集（所有 operator 同 kind 同形）

```ts
type Call = {
  catalog: Catalog; kind: "call"; invocation: Id; dispatch: Id;
  parent: R<"state.index">|null;
  continuation: {relation:"resume"|"retry"; call:R<"state.call">}|null;
  binding: R<"state.binding">|null; attachments: Attachment[];
};
type Return = {
  catalog: Catalog; kind: "return"; invocation: Id; dispatch: Id;
  status:"result"|"checkpoint"|"failed";
  input:R<"state.input">|null; binding:R<"state.binding">|null;
  materialization:R<"state.materialization">|null; attachments:Attachment[];
};
type Index = {
  catalog:Catalog; kind:"index"; invocation:Id; revision:Nat;
  previous:R<"state.index">|null; calls:R<"state.call">[]; returns:R<"state.return">[];
  bindings:R<"state.binding">[]; materializations:R<"state.materialization">[];
  operations:R<"state.operation">[]; input:R<"state.input">|null;
  children:R<"state.index">[]; attachments:Attachment[];
};
type Execution = {actor:Id|null; call:R<"state.call">|null; frame:Id|null; state:"running"|"boundary"|"unknown"};
type AcceptedInput = {state:"never"|"accepted"|"unknown"; revision:Nat|null; material:R<"attachment">|null};
type Registrant = {actor:Id; delegation:R<"attachment">};
type InputRequest = {
  id:Id; base:R<"state.input">; source:R<"attachment">; candidate:R<"attachment">;
  disposition:"pending"|"deferred"|"accepted"|"rejected";
  decision:R<"attachment">|null; ack:Event|null;
};
type Input = {
  catalog:Catalog; kind:"input"; invocation:Id; version:Nat; previous:R<"state.input">|null;
  owner_frame:Id; registrant:Registrant; execution:Execution; binding:AcceptedInput;
  requests:InputRequest[]; barriers:Event[]; attachments:Attachment[];
};
type Arg = {name:Name; origin:"input"|"export"; source:Ref; export:Name|null; materialized:Ref};
type Activation = {condition:Name; subject:R<"state.binding">; observation:"true"|"false"|"unknown"; basis:R<"attachment">};
type Provider = {dependency:Name; selection:"use"|"omit"|"unknown"; entry:Ref|null; mode:Name|null; binding:R<"state.binding">|null};
type Binding = {
  catalog:Catalog; kind:"binding"; invocation:Id; previous:R<"state.binding">|null;
  call:R<"state.call">; signature:R<"signature">; mode:Name;
  args:Arg[]; activations:Activation[]; providers:Provider[]; attachments:Attachment[];
};
type Materialization = {
  catalog:Catalog; kind:"materialization"; invocation:Id;
  binding:R<"state.binding">; returned:R<"state.return">; variant:Name; data:R<"data.json">; attachments:Attachment[];
};
type Action = "index.init"|"call.put"|"return.put"|"child.link"|"binding.put"|"materialization.put"
            |"occurrence.issue"|"occurrence.add"|"occurrence.reset"|"occurrence.omit"
            |"service.record"|"service.order"|"service.dismiss"|"service.issue"|"service.receipt"|"service.qualify"|"host.close"
            |"input.init"|"input.delegate"|"input.focus"|"input.request"|"input.decide"|"input.release";
type Item = {
  id:Id; action:Action; series:Id|null; key:Id|null; subject:Ref|null; record:Ref|null;
  cuts:Cut[]; attachments:Attachment[];
};
type Operation = {
  catalog:Catalog; kind:"operation"; invocation:Id; seq:Nat; actor:Id;
  base:R<"state.index">|null; previous_head:FullCommit|null; branch:string;
  request_hash:string; // lowercase sha256，见第 7 节；不是 authority hash
  items:Item[]; members:MemberWrite[]; attachments:Attachment[];
};
type State = Call|Return|Index|Operation|Input|Binding|Materialization;
```

- Index 初始 revision=1，不是“还未初始化”业务状态；每 publication 恰好一个 Operation，seq=Index.revision 从 1 连续。version/input.revision 从 1 开始；never/unknown 的 revision/material 均 null。Execution.unknown 的 actor/call/frame 全 null，其余两态全非 null。
- 所有 Index 所列 state 归本 workspace 同 invocation；children 是 SnapshotRef、唯一按 child workspace/invocation 识别的子 Index。父仅维护 ref；不镜像子详细账。Call.parent/continuation 为 SnapshotRef；其他槽可在同次 publication 使用 LocalRef。
- dispatch 唯一，Return 精确匹配一 Call，至多一个 Return/dispatch；没有 Return 不等于 failed。resume 指已 checkpoint 的同 invocation/新 dispatch；retry 指另一 invocation（本候选一个 workspace/index 固定一个 invocation，retry 在新 workspace）。result/failed 终结 invocation，不允许后续 input 接受或新 dispatch。checkpoint 可报缺参，保留 input pending；failed 可保留 pending/unknown。
- Call/Return/Binding/Materialization/Input/Operation member 只追加，不覆写；Index 唯一工具派生，不接受手改覆盖。Input.previous 和 Binding.previous 必须单链，fork/删历史拒绝。Index.previous 精确 pinned 老 Index。
- Call.binding=null 时，是普通无 route leaf：immutable 任务材料直接在 attachments，**不造 Binding/Materialization/Input**。其 Return.binding/materialization 也为 null。选用 typed binding 才进入第 3 节。

## 3. 独立 signature/type grammar 与精确 consumer joins

下述也归唯一 catalog，但分别只由第 1 节明确编码的 signature YAML / type.schema JSON / value JSON 消费者解析；TS 是解码后的数据类型，不规定 signature 必须 JSON。state reader 不自动读它们，更不读 attachments。开放 operator/mode/arg/export/condition/dependency 名仅值开放，字段/操作集不开放。

```ts
type Type = {kind:"primitive"|"external"|"file-ref"; primitive:"null"|"boolean"|"integer"|"number"|"string"|"json"|null; ref:R<"type.schema">|null; definition:Name|null};
type ArgDecl = {name:Name; required:boolean; carrier:"value"|"file"; type:Type};
type Export = {name:Name; variants:Name[]; pointer:string; carrier:"value"|"file"; type:Type};
type Condition = {name:Name; materials:Name[]; semantics:R<"attachment">};
type Use = {kind:"loop"|"skill"|"file"; name:Name|null; mode:Name|null; slot:Name|null; ref:Ref|null};
type Dependency = {id:Name; strength:"required"|"optional"; use:Use; activation:Name|null}; // null=always
type Mode = {name:Name; args:ArgDecl[]; variants:Name[]; exports:Export[]; conditions:Condition[]; dependencies:Dependency[]; procedure:R<"attachment">};
type Signature = {catalog:Catalog; kind:"signature"; operator:Name; core:R<"attachment">; semantics:R<"attachment">; modes:Mode[]};
type Property = {name:string; schema:Schema};
type Schema = {type:"null"|"boolean"|"integer"|"number"|"string"|"object"|"array"; enum:JsonValue[]|null; properties:Property[]; required:string[]; additionalProperties:boolean; items:Schema|null};
type StructuralTypes = {catalog:Catalog; kind:"structural-types"; definitions:{name:Name; schema:Schema}[]};
// data.json = 明确选定的 JSON value（含 scalar/null）；不是 State envelope；不是 policy DSL。
```

固定 grammar 约束：

- 名称列表各 namespace 不重名；variant/export membership、condition.materials 指已声明 arg；activation 指已声明 condition。pointer 是 RFC6901 JSON Pointer，拒绝坏 `~` 转义，空 pointer 合法；数组 index 无前导零，`-` 不是读取 index。
- Type.primitive 仅填 primitive；external 仅填 ref/definition；file-ref 三槽全 null，只能配 carrier=file。value 不可 file-ref。Schema 只在 object 用 properties/required/additionalProperties（后者其余类型固定 false），仅 array 有 items，其余空/null；required 必须 properties 子集；enum 非空/去重/逐项同型。无可执行 validator、semantic keywords、任意 extensions/`policy_refs`。
- Use.slot 非 null 时其余 name/mode/ref 全 null；loop 直绑只 name/mode 非 null；skill/file 直绑只 ref=attachment 非 null。动态 slot 不产生物理 locator；Provider 明确选择才有实际 entry。
- value parser 拒绝重复键/非有限数；数值按 exact decimal/rational 比较，不用浮点舍入，bool 不算 integer；`0/false/""/null` 是值，不是 missing。`json` 只指合法 JSON，不赋予权限/状态意义。

| 明确槽/消费者 | 完整 join/行为 |
|---|---|
| Call.binding ↔ 初始 Binding.call | 初始 previous=null；同 invocation、精确 call Ref/dispatch；signature/mode 必须已选。不存在 route 也不强制造记录。未知/重复 args malformed，缺 required 是 scoped pending，owner 可 checkpoint，不伪造无身份 failed。 |
| Arg input | source/materialized 同一 normalized Ref；export=null；value 角色 data.json，file 角色 attachment。缺 Arg ≠ JSON null。 |
| Arg export | source 必须 state.materialization，export 非 null。沿 producer Materialization.binding→真实 Call、returned→真实 Return 双向验证所选精确 dispatch，Return.status=result、variant 在所选 mode，export 声明对该 variant 可用。不能另找同值 producer。 |
| value export | 显式读取 producer data.json 的声明 pointer，核 exporter type，和 receiver materialized(data.json) 做 exact structural equality，再核 receiver type。missing pointer 为 pending，不用 null 顶替。 |
| file export | pointer 所得值只在此槽解码为唯一 Ref、role=attachment；在 producer data 所含 snapshot 归一。receiver materialized 必须相同 logical Ref，不用同 bytes 另一文件替代；不解析附件正文。 |
| Return.binding/materialization ↔ Materialization | typed result 必有精确同 call 的初始/后继 Binding 和非 null materialization；materialization 精确反指 Return/binding。checkpoint/failed 的 materialization 必须 null、不供应 export；其 binding 可指实际所用 Binding。无 typed Call.binding 的 leaf 两者均 null。负 variant 正常 result，不变成 Pass。 |
| Binding.previous | 单链，normalized call/signature/mode/args 全同；只追加 activation，Provider 从 unknown→use/omit、或同 entry/mode 的 discovered(null binding)→actual Binding；不能借 successor 换参数/producer。消费指定 exact Binding，不按到达找 latest。 |
| Activation.subject | 是明确 actor observation 的 exact Binding Ref，不是 qualified boolean。由 subject 的 call/signature/mode/condition/materialized args **只读投影**派生 tuple，不递归读其 activations。导入观察保留 subject；同名/同值 foreign tuple 不匹配。true/false 矛盾 hold，unknown 不当 false，不能删旧冲突。basis 只给 Agent。 |
| Provider | 每依赖至多一行。unknown/omit 的 entry/mode/binding 全 null；use.loop 的 entry=signature、mode 非 null、binding 可 null（仅发现）或实际 matching Binding；use.skill/file 的 entry=attachment、mode/binding=null。直接声明的 name/mode/ref 必须精确匹配；slot 的实际语义选取由 Agent。 |
| active closure | always 或 exact matched true 的 required：缺/unknown/不可读/仅 signature/活动 callable 闭包未闭合均 scoped pending。exact matched false 只标“inactive”，**不是 required 已履行/放行**；foreign false 不能关闭依赖。optional inactive 不读 closure；active optional 明确 omit，fallback 附件由 Agent 判断不减承诺。unknown required 不能放行，其他无关 mode 不停。仅递归已选实际 Binding，循环选中路径 pending，不预造未来 dispatch/JIT route。 |

阅读核心→公开 signature→selected procedure、保证/兼容性、动态发现/可移除/JIT 仍由 Agent 实际履约；机器没有证明“读过”或资格。input candidate 只 opaque；accept 不自动生成 Binding 或宣称旧产出已按新输入生成。后续实际 invocation/dispatch/绑定另显式记录；Return.input 是报告边界选择，不替代 materialization provenance。不存在 signature→Input→signature 暗中递归。

## 4. Operation 唯一动作槽与 issue-ordered 服务算术

所有 Item 总是上述八键；id 在 Operation 内唯一且非空，items 非空、顺序固定。所有 action 的 attachments 仅 attachment；下表不适用的 series/key/subject/record/cuts 必须 null/null/null/null/[]。同一 op 按 item 顺序预检临时模型，最后全图 joins 一次检验；允许同 publication Ref 前指，不允许缺 member。

| action | 非空槽及固定 roles | 转移 |
|---|---|---|
| index.init | 无 | 尚无 Index；seq=1。 |
| call.put | record=state.call | 新 dispatch，验证 continuation/parent/binding。 |
| return.put | subject=state.call；record=state.return | 唯一 matching return；终结标签须与 host.close 同 publication。 |
| child.link | subject=旧 state.index 或 null；record=新 state.index | 二者 SnapshotRef、同 child 身份；首次 subject=null；只改自身 children，旧 child refs 保留在旧 parent commit。 |
| binding.put | subject=state.call；record=state.binding | 初始或 exact successor；加入自身 index.bindings。 |
| materialization.put | subject=state.return；record=state.materialization | 第 3 节双向 joins；加入自身 index.materializations。 |
| occurrence.issue | series=S，key=O，subject=state.call | 固定 (S,O) 的新 ordinal，resolved reviewer invocation 不得重复算新 round；不同已 issue 新轮即使同 reviewer 也保留独立 position。 |
| occurrence.add/reset/omit | series=S，key=O，subject=state.return | 必须匹配已 issue invocation/dispatch 或明确 checkpoint resume 链；settlement 单次且 immutable；需 report/evidence 引用。add/reset/omit 是 owner 操作，不读取 Revise/Pass。 |
| service.record | key=D，series=null，subject=实际直接 child state.call 或 null；record=已知较早 DIRECT state.call 或 null | **事实登记，不是 commission**。已知实际 issue 不要求 lo>=3；须 source/evidence refs，按下述 logical identity 占位。subject=null 只登记待查身份/材料 gap，不猜一个已发生 issue；此时 record=null。相同 D 只允许 gap→明确身份或同身份重复，不可换 invocation。record 非 null 是明确 earlier→subject 顺序观察，不是 arrival 时间。 |
| service.order | key=较晚 D，subject=其直接 child state.call，record=较早 DIRECT state.call | 追加已知实际 issue 的 before 边；两者已登记、不同 logical identity、同 host、附 evidence。允许反向登记时补足偏序；不改已有记录/qualify 时点，不允许环。 |
| service.dismiss | key=仍无已知 actual identity 的 gap D | owner 明确非实际 DIRECT issue/重复误报的处置 evidence；只结束这个 unresolved gap，保留全部原操作。不得作用于任何已知 actual issue，不退款、不消除已有反例；dismiss 后 D 不重用。 |
| service.issue | series=触发 S，key=新 D，subject=本次直接 child state.call；record=当前已知实际最后 DIRECT call 或 null | **mandatory commission＋本次实际 issue 登记**。当时已有未服务 lo>=3，explicit threshold/service-needed evidence，历史身份/顺序无待查 gap、已知实际 issues <3、无未结服务；才可委托。新 issue 在已观察实际前缀之后，record 由工具填该前缀末尾，无既往 issue 才 null。不授权提前发出，也不补签已发生 D。 |
| service.receipt | key=D，subject=该 service 的 state.return | 精确 logical invocation/dispatch 或 checkpoint resume 链；只登记该返回，不 qualify。同一 Return 重报不重复；新 resume 的独立 Return 保留原 refs，qualify 显式选一个 result，不按 arrival 找 latest。failed 仍耗 slot；下次 mandatory issue 仍需 threshold/剩余容量。 |
| service.qualify | key=D，series=本次受服务 S，subject=已 receipt 的 result Return，cuts 非空 | owner **此时明确执行实际 qualified service 操作**，需独立 service/authority/context evidence；实际资格不由 schema 认证。commissioned D 的 S 必匹配其原触发 S；只有 record 的 D 尚无 mandatory commission，须当前另有 established lo>=3＋本次 owner 实际服务证据，不能把早期旧 report 自动冒充后来服务。cuts 含 S、各 series 唯一排序、upto=此操作当时实际已 issue 总数，工具生成。不取 issue-time cut；每 logical D 仅一次；身份/order gap、超额实际 issue 均 hold。 |
| host.close | subject=最终 state.return | result/failed 同 publication；永久 closed。checkpoint 不 close。failed 需 owner 的实际不能完成证据附件；是否真实由语义 owner 负责，不从 slots/旧 triple 自动产生。 |
| input.* | 见第 5 节 | 不改变 occurrence/service 身份、位置、budget。 |

- **同一个 host 全生命周期的一个账**：从本 Index.operations 重放上述统一 Items，已知 actual issue 身份是 resolved child `(workspace,invocation)`，不是 key/dispatch/member/hash/series。所有实际 DIRECT（含提前/违规）都计；self-reflection 不凭名称冒充或排除 DIRECT。语义 owner 对实际类别/事实负责，程序不读附件分类。相同身份的 retransmit、checkpoint resume、executor transfer、不同 D 别名都只占一次；保留各实际 Call refs/别名，D 不可重指其他身份。child Call.parent 必须指本 host 已提交 Index，resolver 核同 host/continuation，不读取私有邻居。
- **record≠commission≠receipt≠qualify**：record 即使只有两次失败也计已发生 E，但不给执行许可、不造第三次失败、不改 occurrence/covered/cuts、不形成 served 边界。service.issue 只作当前合规 mandatory 委托；已被 record 的旧 invocation 不可借 issue 追授资格。实际 authority/独立审查与服务覆盖仍是 owner 源判断；即使实际早发违规也不能退款/改 series/改称 reflection。failed/qualified/输入/迁移均不释放已占容量。最新 failed 可占下一剩余 slot；未结 checkpoint/无 return/result 未 qualify 仍 hold。
- **反向登记与已知顺序**：Operation.seq/item 顺序是观察/登记顺序，不冒充外部 issue 时间。record 可追加已经发生 E；record/明确 order 操作提供的 before 边形成不可删偏序。只有可唯一拓扑排序的实际 issues 才称 known order；null 边不声称“第一个”。新 mandatory issue 还须 actual owner 已确认无物料 gap 的当前 owned cut，不由程序假定历史全知；工具写入当前已观察前缀→新 issue 的边。反向 E 可在以后追加 E→D1，而不插改旧 Op 或移动旧 ordinal。未知顺序仍允许登记/计数，**只 hold 依赖第三实际位置/新 commission/qualification 的动作**，不暂停普通无关 leaf。
- **缺材料有有限去路**：缺 exact Call/实际 identity/直接关系时，record(null) 保留 attributable gap/evidence；read 的已知数量是 lower bound，不当完整余量。owner 暂停该 host 新 commission/qualified 服务/成功 close，取得 pinned Call→同 D record 实际身份；若经实际查证不是 issue，则显式 dismiss 该未识别 gap；若只是同一 identity 别名则去重。无时间 oracle/真假谓词；假 evidence 仍能骗过结构。已知 actual issue 不能 dismiss。循环/冲突顺序、无法获得关键原文、错误历史 qualify：owner 带 gap/影响/next action 向上 checkpoint，不能自动 reset/永久把所有业务 unknown。
- **容量用在委托，不用来抹事实**：known actual identities 的前三个占 lifetime 3 slots；禁止第四 service.issue。若第四 actual 已经违规发生，service.record 仍追加同一账 excess fact/evidence，派生 known>3/excess>0/hold，**不是第四可委托位**，不承诺抹掉现实违规或自动造 failed。此时拒绝新 commission/qualify/result close；真实不能完成由 owner 明确 failed/上报，普通 unrelated 工作不被树式终结。
- service.issue 不是“未来可能 dispatch”的预约。实际 owner 在效果前检查当时 threshold/权限/容量，在真实 issue 事实后通过本入口登记；本地 Git publication 不与外部 dispatch 原子。若外部 issue 已发生而本地写入/回执不明，先 inspect 同 op，再用 record 对真实同 logical invocation 补账，不能新 D 重派。此 bounded Plan 不交付 live dispatch/fencing 后端；有限实验假设源给出的事实/局部观察一致，无法认证实际 grant、独立性、零遗漏或全局时间。
- S/O/D 只为稳定 opaque identities。已有 position/settlement/cut 不 rename、不删、不移序；**reset 是在某已 issue position 登记 owner 的明确 reset settlement，不是清累计史/预算的命令**。相同 reviewer 每个新的 applicable Revise 须 owner add 一次，重复通知/同一 review invocation 不重复；是否 applicable/same problem/ordinary vs direction/真实 reviewer 连续性由实际 owner 阅读证据负责，机器不从 prose 推断，也不能识破语义换系列。
- occurrence.issue 是签发账而非 scheduler；记录真实签发/复核事实不能因已达阈值而从历史删除。threshold/不确定性要求实际 owner 停受影响业务工作；工具不自动执行/授权 reviewer、关闭 sibling 或树事务。未观察外部历史不是零遗漏证明；发现实际 DIRECT 后必须走本账 record，不允许仅放 attachment 留容量账外，不能事后改旧 ordinal 伪造次序。

对每个 S，只重放**最近明确 qualify 覆盖前缀后**的 ordinal；累计史不丢：

```text
(lo,hi) = (0,0)
add         -> (lo+1,hi+1)
reset       -> (0,0)
omit        -> (lo,hi)
unsettled   -> (0,hi+1)
hi<3: 无算术 threshold 阻塞（不是 ready）
lo<3<=hi: possible-threshold，hold/reconcile；不能签 mandatory service
3<=lo: established arithmetic threshold，hold；仍须 owner 源证据才可 issue service
```

service.qualify 的时点决定 cuts，**不取 service.issue/receipt arrival 时点**；post-service 只计严格在该 qualify 操作后 issue 的新 position。此前已 issue 而晚到的结算仍留累计史、不变成新的三次；若证据有新意义，Agent 必须重新 hold/判断，机器不能说“旧所以无关”。必须区分两个机制：

- **capacity/hold**：实际已占三 slots 就不能第四次，无退款。第三个仅 actual recorded/commissioned、receipt 未 qualify、或三个均 failed，不产生最终 qualified 边界。原来未服务 triple 仍是原 triple，不自动导出 `TERMINATION_REQUIRED`/追加普通 failure；不能假 result 越过 hold。实际确实不能完成时，owner 可根据真实证据明确 failed close，不能只把旧三次重数当证明。
- **最终 qualified 后的新三次**：只有按已知实际 issue 顺序排第三的 DIRECT service，在明确 qualify 操作时已被识别为第三、真实 receipt=result、owner 实际 qualify，才有此最终边界；不是登记 arrival 排第三，不要求三个都成功。按该 qualify **操作时点**重放所有当时已 issue 的 series heads（仅查询缓存，不增 wire），只计严格在这些 heads 后新 issue 的 positions；affected-series cuts 仍独立，未覆盖系列旧 triple 不冒充新三次。反向补记不重算旧 qualify 为“新的第三服务”：若旧 qualify 当时只知道两个、后来 E 使它实际排第三，原 cut/史保留，current result/新服务 hold、返回 owner 处理；没有通用 retroactive boundary 修复。excess/gap 或已知顺序冲突也不造 final boundary。只有这个明确最终边界后的新确定 lo>=3 才 transient `TERMINATION_REQUIRED`，拒绝 result close、要求 owner 带实际证据 failed close；机器不自动写 failed。lo<3<=hi 仍 hold/reconcile。

## 5. Input 惰性启用、delegated 决定与局部一致性

- Index.input=null **不声称 never/accepted/unknown**。普通 call 已有 immutable 材料，无更新功能就不 register、不构造 Input/四份 projection。启用时明确 input.init(never 或 unknown、owning frame、registrant delegation、execution、evidence)；never 必须有实际历史证据，找不到记录不是证据。init 不能 accepted，unknown 不能默认 first acceptance。
- Input.owner_frame 固定；logical invocation/D 不因 proposal/accept、executor/frame/registrant 变化而改。Execution 只是登记状态，不证明 live process 已 yield。Registrant 是当前有 delegation 的决定发布者（其真实性须实际 semantic owner 判断）；Operation.actor 必须匹配当前 registrant，**不必等于当前执行 actor**。
- 每 Input 版本相对精确 previous/version+1；requests 旧身份/base/source/candidate 保持不变。Request.base 指该 invocation 的明确 Input；比较的是归一后的 AcceptedInput 三元组，不是只比 Input.version（focus/defer 不换接受基）。caller proposal 从不等于 callee decision。

| action | Item 非空槽 | 允许差异及一致性 |
|---|---|---|
| input.init | record=新 state.input | 从 null，version=1、previous=null、requests/barriers=[]、binding never/unknown；registrant.actor=Operation.actor，evidence/delegation 非空 refs。 |
| input.delegate | subject=旧 Input，record=新 Input | 仅 registrant 及 attachments 改；旧 registrant 发布明确新 delegation；不改 owning frame/输入绑定/预算。 |
| input.focus | subject=旧 Input，record=新 Input | 仅 execution/attachments 改；非 unknown 的 call 必须 matching 本 invocation 已登记 dispatch；记录不是真实 fencing。 |
| input.request | subject=旧 Input，record=新 Input，key=request id | 新 pending，decision/ack=null；base/source/candidate immutable。相同 id/三 refs 重投只查原状态；不同 refs 冲突，不加新计数。 |
| input.decide | subject=旧 Input，record=新 Input，key=request id | pending/deferred→deferred/rejected/accepted；decision 必须 opaque ref 且 item evidence 同 ref。deferred ack=null；final ack=Event(本 Operation,本 item.id)。只允许 exact final replay，不改判。 |
| input.release | subject=对应 barrier 的 Operation，record=新 Input，key=该 barrier item.id | 精确当前 previous 和仍存在的 Event；仅移除这一个 barrier＋attachments。明确影响处置证据；不因 result/文本自动清。 |

各动作未列字段必须保持归一后相同；record.previous=动作前当前 Input（可同 bundle 先前新 member），Index.input 只由工具指最后版本。

**decide.accept**：当前 binding 不能 unknown；Request.base.binding 精确等于当前 binding；execution 必须登记为本 invocation 当前 call、owner_frame、boundary，decision 指 actual semantic owner 的决定材料；机器只核此局部声明/refs，并不证明实际 safe point/authority。允许有 delegation 的 registrant 发布该明确决定。never→revision1；accepted→revision+1，即便 candidate bytes 相同。新 binding.material=request.candidate；Request.accepted/decision/ack 和新增 barrier=同 Event **在同 publication**。多次接受追加 barrier，不抹旧义务。

**reject/defer**：当前 registrant 可基于明确委托登记决定，不要求 owning execution frame/boundary、不要求与 executor 同 actor；binding/barriers 不变。reject 有 final ack，defer 无 ack；它们都不能声称真实授权已验证。release 同样是 registrant 的显式处置登记，真实影响已解决由语义 owner 负责。

**terminal**：host.close/最终 Return 与当前 Index/Input 选择同一 publication。Input 启用时 Return.input 精确指当前版本；result 要无 pending/deferred、barriers=[]、binding≠unknown；never 表示没有接受过更新，**不否定已有 immutable Call 材料**，因此全部拒绝后可据原调用材料 result，无须伪造初始 accepted。此点明确替换 S6 草案强制 accepted 的结果前置。Input 未启用时 Return.input=null。failed 可保留 unresolved；checkpoint 不 close，可缺参。terminal 以后不 request/accept/focus/revive；只读历史/late ack，必要 retry 新 workspace。

ack 仅定位那个 Event，在其 immutable cut 沿 item.record 读取精确 disposition/revision/barriers；late ack 不改 current Input、不回退 revision。known update 未登记的真实竞态不能从空 pending 集合证明不存在；Agent 不得抢先终结。没有 state bool 能赋予新效果权限。unknown→已知旧接受恢复、owner_frame 重绑定、错误 final decision 改判不在本候选转移中：诚实 hold，不能 reset 为 never 或 overwrite。

## 6. 唯一角色/消费表与局部递归

| Role | 唯一明确消费入口/grammar | 禁止捷径 |
|---|---|---|
| state.index/call/return/operation/input | state checker，第 1/2/4/5/7 节 exact；本地 owner/refs/转移 | 不读附件抽取 verdict、authority、same behavior、safe point。 |
| state.binding/materialization | binding consumer，第 2/3 节及选定 signature | 无 route leaf 不调用；不给 policy proof。 |
| signature | 单独 YAML 的独立 signature parser，第 1 节解析边界＋第 3 节解码 grammar | 合法 merges/aliases 不禁用；不遍历未选 modes 的活动闭包，不执行 procedure。 |
| type.schema | 独立 JSON，显式 external Type.ref 或 role-selected check 的 structural checker | 不继承 YAML 编码，不执行 custom validators/semantic fields。 |
| data.json | 显式 binding/materialize/value-export 命令才解析 JSON/类型/指针 | 同 bytes 作为 attachment 时不解析；authorized:true 仍普通值。 |
| attachment | S7 提供 exact bytes，实际 Agent 阅读 | 状态层/签名层无 decoder；不能因扩展名/键长得像状态而升级角色。 |

direction 从自己获准入口读 P@p:index→C@c:index→G@g:index，再选实际 calls/returns/attachments/代码及明确 Git diff；不从父缓存推测子细节，不遍历全局 context。child.parent 可指较早 P commit，避免跨树自引用；父更新自身 child Ref，不写 child。diff 为两明确 FullCommit+限定 Member 集合的 S7 查询，不从 hash 推导语义。user input 原文由父指定集中 owner 目录持有（本调查不搬移/写入），所有调用只持 pinned source refs；目录名/文件顺序不产生 accepted。

## 7. ONE canonical local publication 与 structured shell I/O

存储选择已固定：own workspace 一份 `state/index.json`（每 Git snapshot 的派生 Index），immutable `state/operations/<seq>.json`，其余新 state/value/附件用显式唯一 Member。一个 publication = **一 Operation + 全部新 changed records/字节 + 工具派生 Index → 一个 own Git branch commit**。Index 确定派生：revision=seq、previous=base；四类 record 数组按对应 put item 顺序追加；operations 追加本 Op；input 指最后 input action 的 record（无则原值）；children 按 child.link 精确替换；attachments 只将 Operation.attachments 按 normalized(role,ref) 去重追加，record 内附件仍在各 record，不镜像整图。所有旧 refs 先 anchor、新 refs 才 LocalRef。初始各集合空/input=null。不用四个 independently writable projection/私有 input ledger；counts/current Input/materialization views 全由同一历史工具派生。

```ts
type MemberWrite = {member:Member; receivingrole:Role; sha256:string; mode:"100644"|"100755"};
type PublishArgs = {workspace:Workspace; branch:string; expected_head:FullCommit|null; base:R<"state.index">|null; seq:Nat; actor:Id; items:Item[]; members:MemberWrite[]; attachments:Attachment[]};
type ReadArgs = {at:Ref; select:"record"|"refs"|"counts"|"operation"; seq:Nat|null};
type Request = {version:1; request_id:Id; command:Command; arguments:Args};
type Command = "publish"|"read"|"check"|"workspace.create"|"workspace.init"|"workspace.inspect"|"ref.read-exact"|"git.diff";
// Args 按 Command exact：publish=PublishArgs；read=ReadArgs；check={at:Ref}；
// create/init/inspect={workspace:Workspace}；ref.read-exact={source:Ref,destination:Member}；
// git.diff={workspace:Workspace,from:FullCommit,to:FullCommit,members:Member[],destination:Member}。
type Diagnostic = {item:Id|null; code:Code; phase:"decode"|"preflight"|"apply"|"verify"|"reply"; field:string|null; effects:"none"|"partial"|"unknown"};
type Count = {series:Id; issued:Nat; covered:Nat; lo:Nat; hi:Nat};
type DirectCount = {known:Nat; occupied:Nat; excess:Nat; unresolved:Nat; order:"known"|"unknown"; third:R<"state.call">|null; final:Event|null};
type ItemResult = {id:Id; status:"published"|"replayed"|"not-published"|"unknown"; refs:Ref[]};
type Data = {workspace:Workspace|null; repository:"absent"|"unborn"|"ready"|null; gitdir:string|null; common_dir:string|null; object_dir:string|null; object_format:"sha1"|"sha256"|null; head_ref:string|null; head:FullCommit|null; local_metadata:boolean|null; dirty_members:Member[]; refs:Ref[]; counts:Count[]; direct:DirectCount|null; artifact:Member|null; artifact_sha256:string|null};
type Result = {version:1; request_id:Id|null; command:Command|null; status:"ok"|"invalid"|"conflict"|"unknown"; changed:boolean|null; snapshot:R<"state.index">|null; items:ItemResult[]; data:Data|null; diagnostics:Diagnostic[]};
type Code = "SHAPE"|"ROLE"|"JOIN"|"PENDING"|"BASE"|"REPLAY"|"LIMIT"|"TERMINAL"|"TERMINATION_REQUIRED"|"PATH_BOUNDARY"|"EXISTS"|"NOT_EMPTY"|"REPO_BOUNDARY"|"OBJECT_MISSING"|"MEMBER_INVALID"|"CONTENT_CONFLICT"|"HEAD_CHANGED"|"INDEX_CONFLICT"|"IO_UNAVAILABLE"|"PARTIAL_EFFECT"|"RECEIPT_UNKNOWN"|"UNSUPPORTED";
```

唯一具体规则：

1. stdin 一 UTF-8 JSON request、stdout 恰一 JSON result+newline；无自由 reason/message/status map。request_id 只相关，不是持久 identity。exit0=机械 ok；2=shape/role/非法转移且无 publication；3=已知前提冲突/不可用且确认未 publish；4=partial/unknown。missing/truncated/矛盾回执视 unknown，不能生成业务 failed。unknown.changed=null；已知部分文件写入 diagnostics.effects=partial；不冒充整树 old-or-new。
2. Publish.members 是已在 own D 准备的**新** member 精确 bytes/mode 清单；不接受 arbitrary shell/Git flags/自由 commit message/删除/改旧 member。operation/index 由工具生成，禁止用户作为 member 上传；record Item.ref 必须对应清单 role。其余附件/data 也明确列出，避免夹带 dirty/staged 文件。无关 dirty 可留；已有 staging 冲突拒绝、不 reset/stash。完整 preflight 与低层入口同一校验器，不许低层 put 绕开 Input 转移。
3. `request_hash = sha256(canonicalUTF8({command,arguments}))`：对象键按 Unicode codepoint 排序，JSON 字符串仅转义引号/反斜线及控制字符；控制字符固定小写六字符 `\u00xx`，不采用短转义；无空白，数组不排序；request grammar 只有 exact integers，无浮点；bytes 由 members.sha256 表示。request_id 排除。Operation 保存 branch/members 及对应字段，可在 containing workspace 重建本次 arguments；自身与 Index 不参与成员哈希，避免循环；Input ack/新 refs 用 LocalRef，亦无 self-commit。
4. `(invocation,seq)` 对应唯一 request_hash；**先查已提交同 seq，再比当前 base**。相同 hash 重放返回原 Event/refs/changed=false；不同 hash REPLAY conflict。不存在才要求 seq=current+1、base=当前 pinned Index、expected_head=其 commit、branch=当前具体 refs/heads/...；bootstrap base=null、seq=1、expected_head 是实际已选 repo head/unborn-null。拒绝 HEAD、short hash、stale base、不同 actor 字节偷换。
5. 旧 refs 逐来源 anchor；新记录可互相 LocalRef。全部 items/changed records/index 的 shape+transition+joins 预检后才调用 S7 named-files backend：固定 unsigned、无 hooks/filters/凭据/自动维护，精确 previous_head CAS 更新具体 branch。若后端不能兑现 CAS/干净 staging/owner 边界，UNSUPPORTED，不降级 blind git commit。
6. publication 验证要求 Operation.previous_head 等于真实单 Git parent（初始无 parent 时为 null）；非 bootstrap 时 base.fullcommit=previous_head，Index.previous=base，seq/Index.revision 一致、Operations 前缀不可变且该新 Op/member manifest 对应本次新成员。多 parent/无新 canonical Operation 的后来 commit 不能作新 state.index cut。S7 提供实际 parent/tree diff/bytes，S1 做 catalog provenance joins；**不是 repo 外的语义认证**。
7. 同 invocation 本地 writer 序列化，**不是 daemon/controller/整树 transaction**；Git ref publication 只承诺一个 repo 的选定 commit 指针 CAS。准备文件/index/object 写入可能部分残留；Git + external effects/通知不原子。下层 git.commit-files 是内部函数，不另公开第二 envelope/ledger/状态命令。create/init/inspect/read-exact 使用 S7 指定安全边界；新 create 独立 `.git`，当前获配 linked worktree 不迁移、不谎称物理局部达标。
8. write→commit 得 C→确认 C 内 exact Operation/Index/Return→notification(SnapshotRef+item id)。丢回执先 inspect 选定 H，再 `read(at=H:index,select=operation,seq=N)` 核同 hash/真实 publication；有则重取原 refs，无则只有在确认无该操作且 base 仍匹配时**重试同 seq/hash**。证据不足保持 unknown；不自动换 seq/重做外部效果。仅同 bytes 而无该 Operation 身份不足证明丢失调用成功。
9. bulk items 皆有 stable id，预检临时模型且最终 joins；任何确定非法→整次不 publish，所有 ItemResult.status=not-published，用带 item id 的 diagnostics 区分出错项（其余不能声称 committed ok）。成功全部 published；同操作重放全部 replayed；commit 不明全部 unknown。非 publish 命令 items=[]。一个本地 commit 不出现半套正式 projections；若 IO 已部分准备或 commit 状态未知，整次 unknown/partial，不静默跳坏项、不发新seq。无跨 owner bulk 事务。
10. Result.data 未用字段填 null/[]；所有瞬时 Result 中的 Ref 都必须已归一为 SnapshotRef（它没有供 LocalRef 继承的 containing commit）。read/select=record 返回 refs，由明确 role 消费者读取 bytes，不把语义正文塞 JSON；read/counts 不完整即 PENDING/unknown，无假完整数字。read/select=operation 必 at=state.index、seq>=1，其余 select 的 seq=null。check 明确按 at.receivingrole 路由第 6 节消费者：signature 可独立检查而不造 Binding，data.json 只检查 JSON，attachment 只验定位，不内容探测。diff 只把 exact 两 cut 的 diff 排他保存 own D 指定 destination，data.artifact/artifact_sha256 返回本地未提交 member/digest，**不是 immutable Ref**；需作证据时再由正常 publication 纳入附件得到 pinned Ref，不解释内容、不为查询偷偷发新state commit。create/init/inspect 结果映射 Data 固定槽，created/initialized 由 changed/repository 表达，不另 envelope。read-exact 同样返回已选 source SnapshotRef 与本地 artifact/digest；destination 必 own D、排他/同 bytes no-op，不覆盖不同内容。

read/counts 的 direct 是同一本 Operation 重放的**瞬时查询**，不是私有 ledger/新 state：known=已知不同 actual identities 数（无全知承诺），occupied=min(3,known)，excess=max(0,known−3)，unresolved=未解决 identity gaps 数；order 只有无 unresolved 且偏序唯一时 known。third 只在 known=3/order=known 时指已知实际第三 Call；final 另须那个第三的明确 qualify Event，绝不从 third/receipt 自动填。identity/次序不足时 partial 已知值配 PENDING，不宣称完整“余下可委托数”，不把 external gap 当 known=0；其他命令 direct=null。字段全 fixed，不读 evidence 真伪。

**低阻力 API（规划函数，不另持久 wire）**：共同 `publish(base,seq,actor,items,members)` 构造唯一 Operation；flags/builder 只生成这些 exact 字段，填 null/[]、derive Index/anchor/cuts，不让 Agent 造 parser/手抄 producer values：

```text
bind(call,signature,mode,selections: {name,input:Ref|null,producer:Ref|null,export:Name|null}[])
observe(binding, observations: {condition,value:true|false|unknown,basis:Ref}[], providers: Provider[])
materialize(binding,returned,variant,dataRef)
inputInit(state:never|unknown,owner_frame,registrant,execution,evidence)
inputRequest(id,baseInput,source,candidate)
inputDecide(id,action:accept|reject|defer,decision) / inputRelease(Event,evidence)
settle(series,occurrence,action:add|reset|omit,returned,evidence)
service(action:record|order|dismiss|issue|receipt|qualify,id,series:Id|null,subject:Ref|null,earlier:Ref|null,affectedSeries:Id[],evidence)
```

selections.input 与 producer 恰一个非 null；input 时 export=null，producer 时 export 非 null，roles 由 ArgDecl 推导；工具自动提取/检查实际值和 materialized bytes。首次 bind 必须与新 typed Call 同 bundle（call 可以 LocalRef），不能给已 immutable 的 untyped Call 后补/改 binding；需要 typed provenance 时另发真实 dispatch。materialize 同样与新 typed result Return 一起形成反向 LocalRefs，不补写旧 Return。observe 保留旧 observation/subject，不让 Agent重标旧 false；Provider 字段 null 自动填。service.qualify 的 affectedSeries 只是显式语义选择，工具读取当前 issue 总数产生 cuts。其余 action 直接使用第 4/5 节同形 Item；没有隐藏 request receiver 或开放 options map。输出仍同一 Result；builders 没有绕开最终 preflight 的权限。

## 8. 有限反例、下游阻断、实验边界

| 向量 | 纯机械区分；余下责任 |
|---|---|
| 普通无 route leaf，call/return，input=null | 可直接 result，无初始 register/Binding/Materialization；不声称 never。 |
| 三次同 reviewer 新轮 add；重复通知；out-of-order settlements | 新 issued positions 按 issue 顺序计，重复不加；同 reviewer 真实连续性非 schema 证明。 |
| 仅 hi>=3 / lo>=3 无源 evidence / early service | 均不能 mandatory service.issue；有 lo>=3+explicit evidence 仍不证明 semantic threshold 正确。 |
| 2失败且实际 early/off-policy E 已发生；duplicate/resume；反向登记 | 同一 service.record 计 E 一次，不造 threshold/qualify；补 before 偏序不改旧 cut；剩两个可占位身份，不允许再委托 D3 成实际第四。未知身份/order owned hold，获得原文/明确 order 后可继续；已知 issue 不可 dismiss/refund。 |
| 已有实际第四违规或后来 E 改变旧 qualify 的序位 | 记录 excess/违规证据不授第四位；不得把旧边界重算为新第三服务。仅受影响 host continuation/结果 hold，诚实返回 owner，不伪造 failed。 |
| issue 后又有其他已 issue position，后 qualify；旧 evidence 晚到 | cut 取 qualify 时头，不取 issue 时；旧 evidence 保留累计史，新意义 semantic hold。 |
| 三个 failed / 第三个 issued 或 receipt 未 qualify | slots 不退款、不能第四次；capacity hold，不虚构最终 qualified 边界/新三次；实际不能完成须 owner 独立证据。 |
| 第三个真正 qualify 后新 issue 三次；其前已 issue/未覆盖旧系列 | 仅严格 post-final 新 positions 的确定 triple 才 TERMINATION_REQUIRED；旧 triple 保留 hold/语义复核，不自动 recount；failed close 仍显式有证据。 |
| LocalRef 原含 C1 后原样搬到 C2 | Index builder 必 pin C1；无 canonical Op 的 C2 不合格新 index cut，不能漂移读取。 |
| current registrant 有 delegation，executor 在别 frame running，reject/defer | 可登记明确决定；accept 仍因 owning boundary 声明不满足而阻塞，真实 delegation/安全点不能由字段证明。 |
| 两请求同 binding base / late rev1 ack 在 rev2 后 | 一次接受改变 revision；旧基接受冲突；late ack 只历史，不回滚 current。 |
| unknown binding/未知 submit / terminal 后更新 | 不默认 never/成功；inspect 同 operation；terminal 不 revive，failed 可保留 pending。 |
| actual P/export=0 或 null；给 Q同值/缺 pointer/checkpoint | 前二是值；错 dispatch identity/缺 pointer/checkpoint export 拒绝或 scoped pending。 |
| foreign false/required unknown/unavailable/optional inactive | foreign 不关闭 required；unknown/unavailable hold；optional inactive 不读取闭包；匹配 false 只是 inactive，非 fulfilled。 |
| authorized:true 在 data；报告写 Pass | 合法业务值/opaque bytes，不产生授权/condition/service qualify。 |
| mixed bulk 一项非法 / lost ack / unknown inspect | 确定非法不 publish任何项；已提交丢回执按同 seq/hash 重取；无证据不自动换 seq。 |

**不完整修正要诚实阻断**：无通用 undo/recovery。错误 settled occurrence 会污染该系列后续 bounds、service资格/cut、基于它的 close/结果消费；必须 hold 这些下游、语义复查真实历史，不 rename/reset/refund。错误 accepted decision/伪 delegation 会污染 binding revision、barriers、实际效果/派生 bindings/materializations/结果；保持原 final ack，不 overwrite/假 never；暂停相关效果/成功消费，必要另立有证据修正协议。activation冲突不能删除旧观察洗白；受影响 required 闭包/消费点 pending。错误 exact producer 不能用 successor 换入另一 producer，需新实际 dispatch。未知 publication 则阻断当前 writer 的新seq/依赖其结果的动作，不能靠换ID恢复。已发生外部效果、所有 sibling 和真实授权状态都不由本层回滚。

`unified-catalog-experiment.py` 是 Plan 附件，使用本节源导出的有限合成模型。只检查声明的 Ref anchoring、exact shape 切片、issue 算术/qualification时点、Input一致性/终结、精确producer/activation、bulk/replay/unknown 逻辑；不声称完整 parser/真实 Ref resolver、Git CAS/崩溃、actual delegation/safe point/independence、真实 Agent custody/网络已通过。合成 commits 不是真实证据。普通 output 记录实际运行，旧 37/9 tests 不移作新候选保证。

F1 新旧同 properties 都经选定模型的 `Ledger.apply`。原 20 个 Experiment test bodies 保留；新 F1Properties 的 actual identity / direct / ordering / opaque evidence refs 是有限源 stipulation，不是 boolean authority oracle。计数 property 额外枚举 A/B/C 身份长度 1..4 的 120 序列，期望值独立取 source identities 的集合基数；不是预定 test 数量配额。模型 adapter 的 logical/before/status/evidence 是注入 resolver 事实，**非新持久字段**；actual Call/Return 全 join、checkpoint 多 Return 历史、parent 关系、完整 Item/DirectCount parser、真实 dispatch/Git CAS、真实 service-qualified 语义不在此模型覆盖，仍须父 implementation task。原 0feb output 98 行原样保留，新旧 source hash/相同 properties 的 red/green 追加，不用新绿覆盖旧 judge/source。

本轮另有只读的既有 YAML Loader probe，不是 model 的纯逻辑用例或新 signature parser：原始输出保留首次 4 probes 中 2 failures，一项是真实 merge-sequence 优先差异，一项仅为 fixture 期待 `non-finite decimal literal` 而 helper 实际以 `invalid decimal literal: .inf` 拒绝；后者不表示接受了非有限数。以下从 own root 重现关键差异/精度/拒绝，`-B` 不写 cache；旧 CLI 只读旧 Markdown入口，故此处直接调用其既有只读 helper：

```sh
python3 -B - <<'PY'
import sys, yaml
from decimal import Decimal
sys.path.insert(0, "skills/composable-loops/scripts")
from check_entry import yaml_mapping, Invalid
print("PyYAML", yaml.__version__)
print("merge sequence", yaml_mapping("value: {<<: [{out: first}, {out: second}]}", "probe"))
print("explicit override", yaml_mapping("value: {out: explicit, <<: {out: inherited}}", "probe"))
value = yaml_mapping("value: 0.10000000000000000001", "probe")["value"]
print("exact decimal", type(value).__name__, str(value), value != Decimal("0.1"))
for source in ("value: {out: first, out: second}", "value: .inf"):
    try:
        yaml_mapping(source, "probe")
    except Invalid as error:
        print("rejected", str(error))
PY
```

**联合检验的提供/消费边已固定，未运行项不冒充完成**：S1×S7 真 parent/Index anchoring/单 publication/丢回执；S1×S4 exact producer/null/foreign tuple/JIT；S1×S6 lazy/current registrant/terminal/barrier；S1×S5 owner资格/新轮/qualified cut。可并行检视各自算法，必须在同 catalog 上联合运行后才讨论采纳；本调查不是该 gate。
