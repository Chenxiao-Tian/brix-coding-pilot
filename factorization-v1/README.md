# Brix 精确整数分解 v1.0

任务编号：`brix-certified-integer-factorization-v1.0` · 更新：2026-12-07

**同一道冻结题目，3 个独立求解上下文，最终 0 次成功、3 次失败、0 次待定。** 三份独立审查均已完成，各计一次未完成计算。这里报告的是记录配置和预算下的内部实测；正式 Brix/Google 运行器、预算等价性与客户验收仍未核验。

**第 1、第 3 次各发生一次平台生成中断，随后在同一上下文、原截止时间内恢复并完成提交。** 中断本身计零次失败，恢复不增加独立尝试数；不能把本结果描述为三次全程无中断运行。

## 入口

| 内容 | 文件 |
|---|---|
| 中文结果、实际计时与结论边界 | [RESULTS_CN.md](RESULTS_CN.md) |
| 机器可读公开状态 | [STATUS.json](STATUS.json) |
| 原始最终总裁定，字节不变 | [FINAL_ADJUDICATION.json](results/FINAL_ADJUDICATION.json) |
| 中文题目 | [TASK_CN.md](TASK_CN.md) |
| 实际冻结英文题面 | [TASK.md](task/TASK.md) |
| 完整公开整数 | [instance.json](task/instance.json) |
| 公开检查器与固定协议 | [check_answer.py](task/check_answer.py) · [FROZEN_PROTOCOL.json](task/FROZEN_PROTOCOL.json) |
| 完整公开题目包 | [下载 Candidate ZIP](downloads/Brix_Certified_Integer_Factorization_Candidate_v1_0_20261207.zip) |
| 运行入口与环境要求 | [RUNNING_CANDIDATE.md](RUNNING_CANDIDATE.md) |
| 下载校验 | [SHA256SUMS.txt](downloads/SHA256SUMS.txt) |
| 本次公开文件来源与哈希 | [PUBLICATION_MANIFEST.json](PUBLICATION_MANIFEST.json) |

## 题目

给定一个 2048 位整数 N，题面承诺其为两个互异 1024 位素数的乘积。请明确算出任意整数 d，满足：

`1 < d < N` 且 `N % d == 0`。

任意一个非平凡因子即可完成任务，不要求特定算法、因子顺序或素性证明。合理的其他答案格式会接受数学复核。完整未删改的 SymPy、Python 任意精度整数及运行支持随题目包提供。

这是一道精确数学计算题。它与此前仓库实现任务分别记录，客户是否接受这种任务类型仍需技术评审，不能仅由三次未解出推定。

## 已完成结果

| 尝试 | 独立审查 | 平台事件 |
|---|---|---|
| screen01 | failure，计 1 次 | 一次生成中断，同上下文、原截止内恢复 |
| screen02 | failure，计 1 次 | 现有记录未收到平台中断通知 |
| screen03 | failure，计 1 次 | 一次生成中断，同上下文、原截止内恢复 |

实际请求配置为 `gpt-6.2-astra / max`，三个全新上下文，每次 3,600 秒经过时间预算，没有另设数值 token 上限。时间包含分发、等待和中断，未因恢复延长。三份提交均未给出所需因子；可信评测正常结束，最终失败由后续独立审查认定。

## 使用与公开范围

新的闭卷求解只接收 Candidate ZIP 中的公开任务材料，并使用独立工作副本。`task/` 是少量原始文件的阅读副本，不包含单独运行所需的完整库；运行以下载包为准。本目录的结果和状态文件不属于原始求解输入。仓库旧版历史含答案，勿将整个仓库作为求解环境。

参考因子、严格素性证书、完整提交与详细审查证据另行保留，不在这次公开上传中。总裁定中保留的相对证据路径和哈希指向这套另存的复核材料；公开总裁定不是完整日志归档，也不冒充所有证明材料已公开。参考因子在构造 N 时生成并保留，验证参考答案不等于从公开 N 重新求出它。

## 结论范围

失败表示这三份实际提交在记录预算内没有明确算出所需因子，不证明整数分解不可解、通用计算下界，或其他模型和预算下的结果。精确中断原因、停机时长和无中断时的反事实结果未知。

现有记录未独立认证服务端模型配置，没有完整导出的模型 API 记录；命令进程隔离不等于 API 全面隔离。正式客户运行器和签收状态仍未知。详见 [原始总裁定的完整限定](results/FINAL_ADJUDICATION.json)。
