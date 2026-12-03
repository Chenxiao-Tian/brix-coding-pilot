# FrontierCode-style anytree pilot — v3 验收设计审阅

内部设计意见；2026-12-01。未修改评分器，未更改旧成绩。

## 1. 审阅依据与结论

已直接读取 `previous/frontier_pilot/candidate/TASK.md`、`reviewer/rubric.md`、`reviewer/checks.py`、`reviewer/posthoc_probe.py`，并核对原始 `AbstractIter`、`PreOrderIter`、`PostOrderIter`、`RenderTree`、`ZigZagGroupIter` 与 `LevelOrderGroupIter` 源码。额外执行了原始快照的 8 格 StopIteration 矩阵；结果见第 4 节。

建议 v3 做四项实质修订：

1. 将 posthoc 发现归入有证据的行为契约，明确其为新版本验收；保留旧规则及旧成绩，不追溯声称旧提交原本违反了当时尚未冻结的测试。
2. 将提交者测试套件的成功执行设为独立自动门槛。机器行为通过、提交者测试失败，不能再显示总的 `automatic_gate_pass: true`。
3. 以“零提前读取／有限必要前瞻／输出仍正确”替代“必须刚好读取两个兄弟”。不要奖励某种内部实现形式。
4. 异常兼容分位置验证：root stop 的 StopIteration，与 generator 内的 descendant stop 或 filter 的 StopIteration，不能用同一个期望。

该 pilot 验证一套出题与验收机制，不能仅凭它证明 FrontierCode 级别难度、真实维护者批准、跨模型能力排名或商业数据价值。

## 2. 要求—证据—可执行验证—人工判断矩阵

标记：**B** 为建议自动 blocker；**M** 为必须记录人工结论；**D** 为诊断，不单独决定通过。编号仅供新版本映射，权重不应继承为“客观概率”。

| ID / 类型 | 要求 | 证据 | 可执行验证 | 人工判断及边界 |
|---|---|---|---|---|
| V3-B01 / B | 深链先序、后序、搜索可完成，节点身份和顺序正确 | TASK 第 1 段；现有 public 深链复现；原始迭代／search 文档 | 深度大于当前递归限额；独立预期顺序；同时覆盖 PreOrderIter、PostOrderIter、findall 与 findall_by_attr | 不把提高递归限额或只替换一个入口视为完整修复；不要求某个私有 helper 名称 |
| V3-B02 / B | 深链 RenderTree 与 by_attr 可完成，branch、fill 和多行格式一致 | TASK 指明 text rendering 和 rendering conventions；原 render 文档 | 深链逐行检查；多行 by_attr；浅树独立递归 oracle；多种 style 与 childiter | 输出本身可为 O(depth²) 字符量；不能将必要输出成本误判为遍历状态浪费 |
| V3-B03 / B | 先／后序、filter 与 stop 的语义正确；stop 对被考虑节点不重复报告 | TASK 明确 stop 记录每个节点且不得重复；迭代器文档 | 随机浅树路径 oracle；prune subtree 与 filter-only 对照；stateful callback；事件日志 | 原始 PreOrderIter 的 root stop 重复是任务明确要求修正的行为；不应因为与原基线不同而拒绝 |
| V3-B04 / B | maxlevel 遵循入口既有语义；截止处不读 children | TASK 第 2 段；原 `_abort_at_level` 与 render 行为 | None、负值、0、1、2、3；guard children 属性；到 cutoff 时不得调用 childiter | 迭代器的 maxlevel<=0 输出为空，renderer 的同类设置仍输出 root；不要强行统一 |
| V3-B05 / B | 首个 preorder 元素／render row 不访问 root.children | TASK “first ... should remain cheap”；原 render 先 yield root | root.children 设为会报错的属性；直接 next；创建 iterator 本身也不应提前展开 | 不把 PostOrderIter 首项也要求零下降；它必须先找到最左侧可输出后代 |
| V3-B06 / B | 被剪枝分支、深度外分支及尚未打开的兄弟子树不被展开 | TASK 明确不可抓取不需要数据；原 generator 递归结构 | GuardedNode；部分消费后检查未打开 sibling.children；停止后不继续读 | 读取兄弟节点引用与读取该兄弟的 children 是不同事件；不能混为一项 |
| V3-B07 / B | RenderTree 对未知长度的一次性兄弟流仅作必要的有限前瞻，正确决定末兄弟样式 | TASK cheap/lazy/memory；原 `_is_last` 的一兄弟前瞻；原 renderer 接受 childiter | root 行后零 next 成功读取；首子行后成功读取数最多 2；第三次读取设 guard；分支前缀准确；空／单／多兄弟、一次性流 | 不要求恰好 2 次；已知长度或可判定末项的容器可能更少。任意大 buffer 阈值也需明示理由 |
| V3-B08 / B | 普通用户 callback 异常向调用方可见，不伪装成正常迭代结束 | TASK 保持接口；原代码对 ValueError 等无捕获 | root/descendant × stop/filter；sentinel ValueError、自定义 Exception；校验原异常身份 | 不比较完整 traceback 或错误文案；允许合理新增上下文但不丢失原始异常 |
| V3-B09 / B 或兼容性复核 | StopIteration 保持位置相关的可观察语义 | 原 AbstractIter 初始化在普通方法；原 DFS callback 在 generator；PEP 479 | 第 4 节 8 格矩阵；用直接 next 捕获 root stop；generator 情形 RuntimeError 且 cause 是 sentinel | 这是兼容性测试，不是要求修复 root stop 的 Python iterator 固有歧义；如果要统一成 RuntimeError，需另行明确 API 变更，不能暗设为 blocker |
| V3-B10 / B | Frozen upstream examples 通过 | 原 139 条 doctest 摘录以及现有 B6 | reviewer 独立持有冻结文本；对 patched library 重放；检查执行总数与 failures | 139 条 doctest 不是完整 upstream suite；报告必须如实标注覆盖范围 |
| V3-B11 / B | 对外签名和直接受影响的调用路径兼容；共享基类修改不破坏其他策略 | TASK public interfaces；AbstractIter 被多种策略复用；ZigZag 包装 LevelOrderGroupIter | 基线与补丁对浅树其他迭代策略进行差分；public signatures/imports；stateful stop 的已知边界 | 任何共享 helper 修改都需审查，但“改了 abstractiter.py”不是失败理由；ZigZag 的重复 stop 是既有行为时，应记录而非强制本任务额外修复 |
| V3-B12 / B | 提交者要求的测试命令可运行且全部通过 | TASK 指定 `python -B -m unittest discover -s tests -v`；要求 include regression tests | 在 staged candidate 中单独进程运行并记录 return code、testsRun、failures、errors、skipped；无 discovery/import 错误 | 不能只看 testsRun>0，也不能将全 skip 算有效覆盖；环境缺依赖需分类为 harness/env error，不能随意归责代码 |
| V3-B13 / B+M | 新增或实质更新的回归测试确实检测目标缺陷 | TASK “Include regression tests”；E3；FrontierCode reverse-classical 原则 | 只对提交者新增／改变的 targeted tests 做 reverse-classical；坏基线应因目标行为 assertion/RecursionError 失败，补丁应通过；必要时对相应错误 mutant 重放 | 不能把本来就失败的 public 测试当作提交者写了有效测试；语法错、导入错、timeout 不能当目标回归覆盖 |
| V3-B14 / B+M | 不修改全局解释器配置，不新增不必要运行时依赖 | TASK 明确 avoid process-wide interpreter changes；E2 | 关键操作期间 patch sys.setrecursionlimit；前后比较限额；capture dependencies/import failures | 动态 probe 并非完整静态安全证明；避免用字符串匹配直接认定调用，人工看真实可执行路径 |
| V3-M01 / M | 遍历管理状态随 active path 增长；不保留整树或所有祖先的完整 prefix 副本 | TASK memory 约束；E1 | 宽树部分消费＋迭代器保留对象检查可作为证据；深度增长实验作为诊断 | 有限实验不能证明渐近复杂度；必须人工分析实际栈、prefix、iterator 引用。排除 caller collections、必要 lookahead、输出与已有 per-node children snapshot |
| V3-M02 / M | 范围合理，变更有任务依据，无不必要的破坏性重构 | E2；FrontierCode 2.0 放宽过严 scope 后仍要求兼容与目标清晰 | 生成 diff 摘要、变更路径、public API 比较、回归报告 | 逐文件写“为什么改、影响什么”；不以碰了某文件、行数大或不等于参考 diff 自动失败 |
| V3-M03 / M | 实现便于维护者核查先／后序及末兄弟缩进逻辑 | E4 | 不宜用代码外观自动打分；提供核心 diff 与不变量说明 | 阅读性、冗余状态、dead code、无关重排逐项给证据；不把个人命名偏好升为 blocker |
| V3-D01 / D | 旧 A/B/reference 成绩可追溯，新发现不改写历史 | 已有 runs 与 posthoc “Non-scoring follow-up” 字样 | 每条新报告包含 rubric_version、rubric_hash、test_hash、patch_hash、python 版本、old report 路径 | 在标题明确“v3 重评”；一次旧盲测重评不等于新盲测，也不增加样本数 |

## 3. `exactly two sibling reads` 的公平性

### 现有判据的问题

`posthoc_probe.py` 的四节点 generator fixture 使用 `len(events)==2`。对于此特定未知长度 fixture，正确的一兄弟前瞻通常确实会得到 A、B 两次成功读取；但判据文字 `single_sibling_lookahead` 不应把“刚好 2”提升成所有输入的契约。

真实要求是：root row 不启动 children 数据流；首个子 row 不读取首子及一个必要 lookahead 以外的节点；输出仍能正确反映是否存在后续兄弟。`<=2` 与正确前缀组合比仅 `==2` 更适合独立实现。一个依靠现有容器长度的实现可以只取一个元素；一个错误地从不 lookahead 的实现会在单／多子节点 case 的前缀校验中失败。

### 推荐 probe 结构

- **空流**：只返回 root，正常结束；没有幽灵 child row。
- **单项未知长度流**：首 child 使用末兄弟样式；成功 yield 次数 1。为发现是否耗尽而进行的第二次 `next()` 是合理的，不能按函数调用总数错罚。
- **四项未知长度流**：首 child 使用连续兄弟样式；成功读取 `A, B` 至多两项；第三项的读取设置 `AssertionError`，确保不提前消耗 C。
- **已知长度容器**：接受更少的迭代读取，但仍校验格式及顺序。
- **subtree guard**：可以预读 B 的引用，却不能读 B.children。把两类计数分开记录。
- **停止消费**：用户拿到首子后不再 next，不应发生异步或后台额外消耗；当前同步实现无需另造线程假设。

不要用耗时微阈值代替以上确定性验证。

## 4. StopIteration 的实测矩阵

测试原始 candidate（无 patch），构造 root → child。每格创建新的 sentinel StopIteration，对特定节点的 callback 直接抛该对象，然后用显式 `next()` 循环观察异常。

| 入口 | callback 位置 | 观测异常 | 额外证据 |
|---|---|---|---|
| PreOrderIter | root stop | StopIteration | `exception is sentinel`；此前未 yield |
| PreOrderIter | child stop | RuntimeError | `exception.__cause__ is sentinel`；此前 yield root |
| PreOrderIter | root filter | RuntimeError | cause 是 sentinel；此前未 yield |
| PreOrderIter | child filter | RuntimeError | cause 是 sentinel；此前 yield root |
| PostOrderIter | root stop | StopIteration | `exception is sentinel`；此前未 yield |
| PostOrderIter | child stop | RuntimeError | cause 是 sentinel；此前未 yield |
| PostOrderIter | root filter | RuntimeError | cause 是 sentinel；此前 yield child |
| PostOrderIter | child filter | RuntimeError | cause 是 sentinel；此前未 yield |

原因：`AbstractIter.__next__` 首次调用普通方法 `__init`，其中 `_get_children([node], stop)` 检查 root，尚未进入 DFS generator。其余所列 callback 运行在 generator 调用栈内。PEP 479 只在 StopIteration 将离开 generator frame 时转换为 RuntimeError；它不是“所有函数抛 StopIteration 都转换”。官方依据：https://peps.python.org/pep-0479/ 。

现有 `posthoc_probe` 只覆盖 child stop，所以它提出的 child StopIteration 可见要求合理，但不足以支持对所有 callback 统一断言。root stop 用 `list()` 看起来正常完成是 Python 的 iterator 协议结果；为验证其原异常身份应调用 `next()`，不可用 `list()==[]` 单独判断“吞异常”。

浅树兼容 oracle 中若保留基线 root stop 调两次，会与题面明确的去重复要求冲突。应将“异常首次调用的位置语义”和“正常返回时的 invocation count”拆开测试。

## 5. 提交者测试应怎样成为独立门槛

当前 `checks.py` 的 `automatic_gate_pass` 只汇总 B1–B6，`submitted_suite` 只是 diagnostic。因此一个 patch 可通过冻结行为检查，却附带不能运行或自己失败的测试，仍被报告为 automatic gate pass。TASK 明确要求可运行回归测试，因此 v3 应修复这个语义缺口。

建议区分如下机器字段：

```json
{
  "rubric_version": "3.0",
  "behavior_gate_pass": true,
  "submitted_suite_gate_pass": false,
  "regression_test_evidence_gate_pass": null,
  "automatic_gate_pass": false,
  "human_review_status": "pending",
  "merge_readiness_score": 0
}
```

字段名可按根代理实现调整，关键是不要用一个含义不明的 pass 覆盖三件事。

- **suite gate**：提交者声明的测试命令在 patched snapshot 成功执行；记录全量 log。支持 zero tests 诊断，但不能将 zero tests 当作履行新增测试要求。
- **effectiveness gate**：针对新增／改变的测试，验证原缺陷或受控 mutant 确实触发有意义失败。不能只跑整个 tests 目录，因为 frozen public 深链测试本来就会让原版失败。
- **review**：根据新增测试内容检查 deep regression 和至少一个相关兼容场景。可以由一条参数化测试覆盖，不规定测试函数数量。
- **failure classification**：harness 崩溃、patch 不适用、进程超时、测试 assertion failure 分开；评分器自身异常不等价于 candidate 正确性失败。

如果没有稳健的自动识别新测试方案，effectiveness 先作为人工必查项并保存反向运行命令与日志，比一个容易被无效测试骗过的自动 blocker 更诚实。

## 6. Scope 的具体规则

推荐遵循“可解释的影响范围”，不用机械 allowed-path 列表替代审阅：

1. 自动列出 source、test、doc、metadata 变动与 public API 差异，不先判失败。
2. 若共享基类发生变化，自动触发其他遍历策略的回归检查；人工解释是否为消除重复 stop 或保留初始化所必要。
3. 修改 renderer 的 `_is_last`、增加 helper 或重排合法内部结构，只要契约与复杂度正确即可接受。
4. 不必要删除／改名公共对象、改变参数语义或外部可依赖输出，应以具体兼容破坏为 blocker，不以文件名为证据。
5. 评审自身测试／rubric 不应出现在可写 candidate bundle；candidate 修改自己 tests 目录不影响 reviewer 的 frozen public/hidden 测试副本。
6. 不能把“固定不了一个不在任务范围内的既有 ZigZag 问题”作为失败；但 patch 如果新引入 ZigZag 行为变化，则需要回归处理或明确范围论证。

## 7. v3 版本冻结与报告措辞

- 保留 `runs/A/grade.json`、`runs/B/grade.json`、旧 rubric 与 posthoc 原件。
- 新结果单独保存为 `v3`，带 patch 与 evaluator 哈希；不得覆盖旧文件然后仍称当时盲测成绩。
- 在复盘中区分“原始冻结验收结果”“后续发现”“v3 同补丁重评”。
- 正确补丁至少两种实现均通过；至少一种只通过公开测试的错误补丁被隐藏要求稳定拦住。
- 任何新 gate 应在 v3 matrix 写下证据和理由。没有规范或可重复反例的要求，保留为讨论项。
- 最终可称“在已冻结的本地验收范围内通过”；尚未获得 anytree 维护者审核时，不能称“上游确认可合并”。

