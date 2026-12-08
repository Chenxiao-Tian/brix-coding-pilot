# Harbor 原始执行证据｜2026-12-08

本目录归档已完成的 GitHub Actions 运行，供 Alex 直接复核。ZIP 与 GitHub 原始 artifact 字节一致；下表链接到从 ZIP 原样抽出的 trial 结果和验证指标。

- [Actions 运行 #47966304995](https://github.com/Chenxiao-Tian/brix-coding-pilot/actions/runs/47966304995)
- [Job #147140888393](https://github.com/Chenxiao-Tian/brix-coding-pilot/actions/runs/47966304995/job/147140888393)
- 被测代码：[`b282ce0f987fe330249510a789d2d1ce08ab197e`](https://github.com/Chenxiao-Tian/brix-coding-pilot/tree/b282ce0f987fe330249510a789d2d1ce08ab197e/oracle-v2)
- 环境：GitHub Ubuntu 24.04 runner、Python 3.12.16、Harbor 0.28.0、Docker。
- Job 完成：2026-12-08 01:57:37 UTC / **北京时间 09:57:37**。

## 六次 trial

| 任务 | Oracle 原始结果 | Oracle 数学核验 | NOP 原始结果 | NOP 原因 |
|---|---|---|---|---|
| 子集和 v2 | [reward = 1](trials/oracle/subset-sum-v2/result.json) | [22 项，精确差为 0](trials/oracle/subset-sum-v2/metrics.json) | [reward = 0](trials/nop/subset-sum-v2/result.json) | [answer_missing](trials/nop/subset-sum-v2/metrics.json) |
| MinRank v2 | [reward = 1](trials/oracle/minrank-v2/result.json) | [GF(2) 秩 = 64](trials/oracle/minrank-v2/metrics.json) | [reward = 0](trials/nop/minrank-v2/result.json) | [answer_missing](trials/nop/minrank-v2/metrics.json) |
| Clique32 v2 | [reward = 1](trials/oracle/clique32-v2/result.json) | [32 点、496 对边全存在](trials/oracle/clique32-v2/metrics.json) | [reward = 0](trials/nop/clique32-v2/result.json) | [answer_missing](trials/nop/clique32-v2/metrics.json) |

六份结果均为 `exception_info: null`、`reward_valid: true`、`verifier_environment_mode: separate`。工作流对每组三题的完成数和奖励逐项断言。verifier 容器使用 `no-network`；agent 配置允许联网。这里验证参考解与评分流程，不报告模型难度或模型失败次数。

## 完整记录

| 文件 | 内容 |
|---|---|
| [summary.json](summary.json) | 运行、提交、环境、artifact 哈希、逐题奖励与证据映射 |
| [harbor-validation.zip](harbor-validation.zip) | 原始 40,895 字节 artifact，67 个文件，含 Harbor config/lock、trial 结果、答案、评分指标和版本记录 |
| [github-job.log](github-job.log) | 从 GitHub 读取的完整文本执行日志 |
| [source_sha256_at_tested_commit.txt](source_sha256_at_tested_commit.txt) | 被测提交原有的源码清单，按该提交的 oracle-v2 根目录解释路径 |

原始 ZIP 的 SHA-256：

```text
49f0b296b35e21986e5d73b5a0904c1690a603c85c700bf801fbc9c8d1301378
```

GitHub artifact 的保留期截止 2027-01-07；本目录已保存同一 ZIP 及可阅读结果，查看与下载无需依赖原 artifact 的持续保留。新文档和交接证据对应的完整哈希清单见上层 [SOURCE_SHA256SUMS.txt](../../SOURCE_SHA256SUMS.txt)。

[返回 Alex 评审总览](../../README.md)

