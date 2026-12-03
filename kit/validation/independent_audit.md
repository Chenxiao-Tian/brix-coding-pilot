# anytree FrontierCode pilot 独立复核

日期：2026-12-01。范围：只读恢复的历史候选快照、两版参考补丁、评分器及 A/B 提交；所有新实验均保存在 audit_work。以下新测试和变异是事后校准，不可解释为前瞻模型通过率。

## 结论

历史结果可以复现。没有在本轮找到参考 v2 在明确任务契约下的新功能错误；但原评分器仍可被三类具体错误提交通过。已构造补丁并重放，建议将其作为 v3 校准对照保留。

| 提交 | 原六组技术门槛 | 旧补充检查 | 提交 unittest | 新14项行为探针 |
| --- | --- | --- | --- | --- |
| 原版 | 不通过，20/70 | 不通过 | 既有深树复现失败 | 13/14 |
| 参考 v2 | 通过，70/70 | 通过 | 9/9 | 14/14 |
| 旧盲做 B | 通过，70/70 | 通过 | 10/10（本轮重放） | 14/14 |
| eager_dfs_children | 通过，70/70 | 通过 | 9/9 | 12/14 |
| suppressed_filter_stopiteration | 通过，70/70 | 通过 | 9/9 | 10/14 |
| failed_submitted_test | 通过，70/70 | 通过 | **9通过、1失败** | 14/14 |

最后三项都是本次人为注入的错误对照，并非新的模型作答。不得把表格中的各行当作抽样独立试次。

## 发现一：遍历可提前耗尽惰性兄弟，仍过全部旧机器检查

严重性：高，影响有效性。

最小变异是将参考 `_depth_first` 的 `iter(node.children)` 换成 `iter(tuple(node.children))`。对于普通 anytree 节点，children 本就是 tuple，行为表面相同；对题面明示的惰性适配器，这会在返回首个孩子前读取所有兄弟，并创建与宽度成正比的新集合。该集合不是调用方提供的集合，也不属于渲染器的前瞻开销，因此与题面的活动路径存储约束冲突。

旧 `checks.py` 的 DFS 惰性检查采用普通 Node 子类，只拦截 children 属性访问，未采用一次性惰性兄弟流。旧 `posthoc_probe.py` 的宽树检查仅覆盖 RenderTree。因此这个变异既通过原六组门槛，也通过两项后补检查，提交自测仍9/9。

新增探针用128个孩子的一次性流，在返回第一个孩子时观察已获取数量。参考 v2 和 B 均只获取1个；变异获取全部128个。断言只要求不得耗尽整个流，不要求必须恰好获取1个。该探针可以抓全量物化，但有限输入本身不能证明渐近存储复杂度；人工 E1 仍须审查。

文件：`eager_dfs_children.patch`、`eager_dfs_children.json`。

## 发现二：filter_ 的 StopIteration 可被静默吞掉

严重性：高，影响错误传播和结果完整性。

变异在参考 DFS 中包装 filter_：捕获 StopIteration 并返回 False。原 `callback_errors` 只测试 ValueError；旧补充检查只测试 stop 的 StopIteration。因此变异全部通过旧技术检查，但用户过滤器出错时遍历正常完成，并把对应节点当成不匹配。

新增矩阵覆盖 PreOrderIter/PostOrderIter 与 root/child 的四个位置。原版、参考 v2 和 B 都把此异常转换为 RuntimeError，且 `__cause__` 保留原始异常对象；变异在四个位置全部失败。断言不比较错误文本或私有函数名称。

文件：`suppressed_filter_stopiteration.patch`、`suppressed_filter_stopiteration.json`。

## 发现三：失败的随补丁测试不影响 automatic_gate_pass

严重性：高，若把技术通过解释为可合并；原文保留人工评审时属于明确自动覆盖缺口。

在参考 v2 中新增 `test_deliberate_failure.py`，仅含一项必然失败的 unittest。旧 grader 输出 submitted_suite.pass=false、failures=1，同时仍输出 automatic_gate_pass=true、raw_automatic_points=70；旧补充检查也通过。原 E3 人工审查可以发现这个问题，但自动技术结论与“提交可运行回归测试”的要求不一致。

建议自动技术通过必须同时满足冻结行为检查和提交测试成功；测试发现错误、收集错误、失败和空测试集要明确区分。若检查新增测试是否有效，不能仅把完整 suite 在原版上跑红：原有 public deep_preorder 本来就会失败。应单独重放新增/修改测试，或由人工 E3 审查其覆盖与实际反例。

文件：`failed_submitted_test.patch`、`failed_submitted_test.json`。

## 边界：root stop 的 StopIteration 不应未经说明升级为新门槛

原版和参考 v2 在初始化阶段调用 root 的 stop；这个调用不在生成器主体内。它抛出的 StopIteration 会被迭代协议解释成结束，`list(...)` 返回空列表。该行为也是 B 的现状。

这并不优美，但它是现有行为。题面同时要求保留公开行为；如果新增门槛要求这里必须 RuntimeError，将同时拒绝原有参考与 B，且实质扩展了任务范围。新脚本只记录这一行为作为不计分诊断。需要改变时应先明确题面、参考补丁和验收版本，而不是暗中补一项测试后宣称历史作答失败。

## callback 顺序需要准确表述

旧 PostOrderIter 会先对兄弟批量执行 stop，再进入第一个孩子；参考 v2 以按需深度优先方式调用。对于 root->(A,B)、A->A1，旧 stop 顺序是 root,A,B,A1，新顺序是 root,A,A1,B。题面强调日志不重复、按需消费，参考选择具有合理依据，但不宜声称“一切历史回调先后顺序完全保持”。已冻结测试主要检查各节点次数与 filter_ 顺序，并没有锁定原版的兄弟批处理时序。推荐在 v3 说明“节点输出顺序保持；深度优先访问按需进行；每个实际考虑节点 stop 一次”，并把这视为本题明确需求。

## 完成的新探针

`probes_v3.py` 使用标准库，接收 `--snapshot PATH`。以隔离 Python 启动，确认实际导入来源在给定快照中。输出：

- `status: completed`；
- `probes: [{id, pass, detail}, ...]`；
- `pass` 为14个断言的合取；
- `diagnostics.root_stop_StopIteration` 不参与通过判断。

14项覆盖：惰性 DFS 两项；filter_ 的 StopIteration 四项；children 属性的 ValueError 六项；childiter 调用期与迭代期 ValueError 两项。异常检查保留原始异常身份或 PEP479 cause，不比较参考实现文字。

运行完成退出码0，不等于被测提交通过；调用方须读取 pass 字段。脚本未提供外部不可信代码的安全隔离，本轮只用于可信本地校准样例。

运行命令示例：

```sh
python -I -B probes_v3.py --snapshot /path/to/staged/candidate
```

完整新矩阵：`probes_v3_results.json`。历史原封不动重放：`regrade.json`。

## 建议整合顺序

1. 保留旧冻结门槛和旧分数，另发布带版本及哈希的 v3 结果。
2. 新行为探针与提交测试状态进入明确的自动决策；保留逐项证据。
3. 用三个人为错误对照、参考 v2 与不同写法的旧 B 校准，确认既拦错误也接受替代实现。
4. 自动通过后仍需人工评审活动路径存储、有效新增测试、范围和可读性。只把此结果称作机制校准，不推导客户采购意愿、上游合并承诺或目标模型难度。
