# v8：三条路线的独立筛查

## 后续审阅勘误（2026-12-03）

PatchFlux v8/v8.1 的私有评分器还存在一个题面未声明的额外 Hessian 对称性拒绝条件。原 v8 模型实际通过所有检查，该 PASS 记录保持不变；v8.1 没有独立模型成绩。旧版本作为历史证据保留，后续验收请使用 [PatchFlux-N v9.1](../v9/README.md) 的明确验收合同。该新版已完成工程验证，模型校准仍在进行，不能视为难度合格结论。

三道不同任务各完成一次新的模型尝试，独立自动评分中有 **3/3 个任务通过**。完整逐项状态见 [STATUS.json](STATUS.json)。不同任务不能拼成同一道题的三轮 pass@3。继续开发更有挑战的版本，当前不声称任何任务达到 Brix 的正式难度要求。

| 任务 | 本次冻结提交的自动评分 | 题面 |
|---|---|---|
| DeltaLedger v8 | PASS | [题面](deltaledger/candidate/TASK.md) |
| ReplicaTree v8 | PASS | [题面](replicatree/candidate/TASK.md) |
| PatchFlux v8 | PASS | [题面](patchflux/candidate/TASK.md) |

## 工程内容

- DeltaLedger：原子批量图更新、递归关系、事务增量与精确持久化恢复。参考验收包括 57 个行为测试、11 类完整资源工作负载和 11 类独立完整快照检查。
- ReplicaTree：因果乱序、选择性撤销、历史树移动、分支合并和不可变视图。参考验收包括 318,405 次独立断言、2,416 次随机提交、766 次合并及 3 类完整资源工作负载。
- PatchFlux：非协调混合有限元、方向与悬挂接口、物理压力规范，以及材料和几何参数的完整梯度与 Hessian 向量积。原 v8 包含 25 组独立 oracle 检查和 3 类完整资源工作负载。

这些参考与控制检查证明工程可实现，不是目标模型失败次数。历史源码回放和错误算法控制均不计为模型尝试。

## 下载

| 候选版本 | ZIP | tar.gz |
|---|---|---|
| DeltaLedger v8 | [ZIP](downloads/Brix_DeltaLedger_v8_Candidate.zip) | [tar.gz](downloads/Brix_DeltaLedger_v8_Candidate.tar.gz) |
| ReplicaTree v8 | [ZIP](downloads/Brix_ReplicaTree_v8_Candidate.zip) | [tar.gz](downloads/Brix_ReplicaTree_v8_Candidate.tar.gz) |
| PatchFlux v8，保留原筛查输入 | [ZIP](downloads/Brix_PatchFlux_v8_Candidate.zip) | [tar.gz](downloads/Brix_PatchFlux_v8_Candidate.tar.gz) |
| PatchFlux v8.1，历史修订包 | [ZIP](downloads/Brix_PatchFlux_v8_1_Candidate.zip) | [tar.gz](downloads/Brix_PatchFlux_v8_1_Candidate.tar.gz) |

[SHA-256](downloads/SHA256SUMS.txt) · [实际解压校验](ARCHIVES.json) · [英文样本说明](SAMPLE_CARD_EN.md)

八个压缩包都已实际解压并逐文件核对冻结哈希。ZIP 使用标准 DEFLATE，另提供 tar.gz。

## v8.1 修订说明

独立审计发现 PatchFlux 原参考实现对极大非法整数的异常类型不符合题面，以及未归因的进程退出分类过于确定。v8.1 已修复两项问题，增加 24 个公开契约范围内的非法整数回归调用，并通过 29 个完整 gate、9 个公开测试方法和 5 个针对性评分控制。数值问题、误差容限与运行预算不变。

原 v8 的题面、评分器和筛查结果未被改写；v8.1 尚无新模型试跑结果。任何无法归因的退出都需要检查原始日志后再判断，不能仅凭总体 FAIL 标签计为能力失败。

## 模型与发布边界

探索调用请求 `gpt-6.2-astra` 和 `max`，每次使用新上下文，没有人为短开发期限，也没有在提交前提供私有评分反馈。提供方实际模型身份与 token 用量不可见；共享目录的指令边界不等于强制文件系统隔离。

Brix 的精确部署、harness、“8 小时 token 预算”的计量方式仍未验证。因此正式 pass@3 保持 null。完整参考、评分器、原始提交和审计证据在单独私有评审包中。

独立求解只使用对应 Candidate 导出目录。旧仓库历史包含早期答案，不应把整个仓库挂载给求解模型。本项目为原创任务，不代表官方 FrontierCode 题目或 Brix/Google 的接收决定。
