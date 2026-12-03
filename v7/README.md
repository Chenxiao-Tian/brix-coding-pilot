# v7：三条独立路线的筛选记录

**三道任务均已完成参考实现验证和一次全新模型筛选，三次均自动通过。当前没有达到 Brix 难度门槛的证据，继续开发下一轮。**

这是三道不同的题，每道各一次试跑，不能合并成某一道题的三轮 `pass@3`。

| 任务 | 核心工程要求 | 独立评分结果 | 题面 |
|---|---|---|---|
| DeltaLedger | 递归关系、事务增量、图删除、原子提交和精确恢复；新增有共同枢纽的局部更新 | 49 项功能测试、9 类资源检查、9 类完整状态复核通过 | [TASK.md](deltaledger/candidate/TASK.md) |
| SpanWeave | 压缩文本、不可变分支历史、重叠隐藏效果、撤销、稳定位置和按秩访问 | 6 项公开测试、10,127 次独立断言、3 类完整资源检查通过 | [TASK.md](spanweave/candidate/TASK.md) |
| AsterScope | 电路定义状态空间、精确时序查询、公平无限路径、不可变修订和精确计数 | 6 组完整独立评分通过，包括 80 位编码状态空间 | [TASK.md](asterscope/candidate/TASK.md) |

上述为冻结提交的本地评分器结果。代码复核未发现针对具体测试的答案、评分器干预或越界修改；读访问边界由指令约束，没有经过强制文件系统隔离证明。自动通过和客户最终接受是不同状态。

## 下载求解输入

| 任务 | ZIP | tar.gz |
|---|---|---|
| DeltaLedger | [ZIP](downloads/Brix_DeltaLedger_v7_Candidate.zip) | [tar.gz](downloads/Brix_DeltaLedger_v7_Candidate.tar.gz) |
| SpanWeave | [ZIP](downloads/Brix_SpanWeave_v7_Candidate.zip) | [tar.gz](downloads/Brix_SpanWeave_v7_Candidate.tar.gz) |
| AsterScope | [ZIP](downloads/Brix_AsterScope_v7_Candidate.zip) | [tar.gz](downloads/Brix_AsterScope_v7_Candidate.tar.gz) |

[SHA-256 校验](downloads/SHA256SUMS.txt) · [解压校验记录](ARCHIVES.json) · [机器可读状态](STATUS.json)

所有压缩包均实际解压并逐文件核对冻结哈希。ZIP 使用标准 DEFLATE，不含密码；也提供 tar.gz。给求解模型只提供对应 Candidate 目录，勿把整个仓库用作求解工作区：旧版归档包含答案。

## 试跑条件与结论边界

调用时请求模型选项 `gpt-6.2-astra`、推理强度 `max`，每次使用新上下文。没有施加 25 分钟等人为短时编写期限，也未在提交前反馈私有评分结果。服务实际解析的模型版本与 token 用量不可见，因此不把这些探索记录写成客户指定部署的正式结果。

客户提出的“gpt 6.2 max、8 小时 token 预算、跑 3 轮、pass@3 < 1”仍需按其实际配置执行。每道题的一次筛选通过不能推导正式 pass@3；旧模型源码在新工作负载上失败也不能计作一次新模型失败。

完整参考解、独立评分器、原始输入输出、冻结提交和人工代码复核记录保留在单独的评审包中。下一轮会继续增加有实际工程意义的难点，保留本轮全部通过结果。
