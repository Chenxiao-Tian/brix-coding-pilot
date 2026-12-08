# Oracle v2｜Alex 评审入口

**三题均已提供从公开输入计算答案的可执行参考解，并通过 Harbor 0.28.0 / Docker 实跑：Oracle 三题均为 1，NOP 三题均为 0，六次均无异常。**

[PR #1：评审与版本差异](https://github.com/Chenxiao-Tian/brix-coding-pilot/pull/1) · [GitHub Actions 原始运行](https://github.com/Chenxiao-Tian/brix-coding-pilot/actions/runs/47966304995) · [完整验证记录](validation/harbor-run-47966304995/README.md) · [机器可读状态](STATUS.json)

## 先看什么

| 任务 | 中文解法与正确性说明 | 可执行 Oracle | Harbor 结果 |
|---|---|---|---|
| 固定个数子集和 v2 | [精确折半搜索](tasks/subset-sum-v2/README_CN.md) | [solve.sh](tasks/subset-sum-v2/solution/solve.sh) · [Python 入口](tasks/subset-sum-v2/solution/solve.py) · [C++ 实现](tasks/subset-sum-v2/solution/solver.cpp) | Oracle **1**；NOP **0** |
| 结构化 MinRank v2 | [GF(2) 线性代数推导](tasks/minrank-v2/README_CN.md) | [solve.sh](tasks/minrank-v2/solution/solve.sh) · [Python 实现](tasks/minrank-v2/solution/solve.py) | Oracle **1**；NOP **0** |
| Clique32 v2 | [位集分支搜索与着色上界](tasks/clique32-v2/README_CN.md) | [solve.sh](tasks/clique32-v2/solution/solve.sh) · [Python 实现](tasks/clique32-v2/solution/solve.py) | Oracle **1**；NOP **0** |

三题的 Harbor 标准入口都位于各自 `solution/solve.sh`。求解器从公开输入重新计算，输出 `/app/answer.json`；评分器接受任何满足数学条件的答案。

实际验证得到：子集和选出 22 个不同索引，精确整数和之差为 0；MinRank 的 GF(2) 秩为 64；Clique32 找到 32 个不同顶点，496 对边全部存在。详见[逐题原始结果](validation/harbor-run-47966304995/summary.json)。

## 版本变化必须一起评审

| 项目 | 原始 v1 | 此次 v2 |
|---|---|---|
| 子集和 | 512 个数，选 256 个 | 44 个数，选 22 个；仍使用 512 位整数 |
| MinRank | 近随机仿射矩阵 | 同样是 128 阶、512 个系数、秩 ≤ 64；新增明确公开的共享像空间与商映射秩保证 |
| Clique32 | 16,384 个顶点 | 重新构造 1,024 个顶点；仍要求 32 团 |
| 三次独立失败证据 | 属于各自冻结的 v1 | **不能沿用；v2 尚无正式模型试跑结果** |

这些 v2 补齐了“有可执行计算参考解”的交付要求，没有证明原始 v1 的大规模随机实例已被求解。当前可以评审参考解、题面、验证器与复现流程；目标模型难度、四次正式模型试跑和 Brix 最终接受仍待完成。

## 复现已验证的版本

需要 Git、Docker、Python 3.12。以下命令固定在已完成首次 Harbor 验证的代码提交，日志写到仓库之外，避免覆盖随包历史证据：

```bash
git clone --single-branch --branch oracle-solutions-v2-20261208 https://github.com/Chenxiao-Tian/brix-coding-pilot.git
cd brix-coding-pilot
git checkout b282ce0f987fe330249510a789d2d1ce08ab197e
python3 -m venv .venv
.venv/bin/python -m pip install harbor==0.28.0

.venv/bin/harbor run -p oracle-v2/tasks -a oracle -n 1 --jobs-dir ../oracle-v2-review-runs --job-name oracle
.venv/bin/python oracle-v2/check_harbor_results.py ../oracle-v2-review-runs/oracle --expected 1 --count 3

.venv/bin/harbor run -p oracle-v2/tasks -a nop -n 1 --jobs-dir ../oracle-v2-review-runs --job-name nop
.venv/bin/python oracle-v2/check_harbor_results.py ../oracle-v2-review-runs/nop --expected 0 --count 3
```

该提交之后的本次交接更新只补充评审导航、说明与证据；求解器、数据、评分器和工作流保持字节不变。没有 Docker 时，可依照[中文运行说明](README_CN.md)执行本地复核；本地结果与 Harbor 结果分别留档。

## 证据与后续试跑范围

首次容器运行于北京时间 **2026-12-08 09:57:37** 完成。GitHub 的原始 artifact 已逐字节下载并校验 SHA-256，完整 ZIP、六份 trial 结果、评分指标和运行日志保存在[证据目录](validation/harbor-run-47966304995/)，可直接从仓库查看，不依赖 Actions artifact 的保留期。

人工评审可查看本分支全部文件。Harbor 的 agent 镜像只复制公开数据，Oracle 的 `solution/` 由框架单独注入；verifier 使用独立、无网络容器，只读取答案。**agent 环境当前允许联网**，因此本次通过的是参考解与评分流程验证。后续独立难度试跑需隔离公开参考解，使用适当的网络限制或另行冻结的未公开实例，并重新记录模型与预算。

## 本次请 Alex 评审的内容

1. 参考实现和数学说明是否满足 Oracle 交付要求。
2. 三项明确列出的 v2 规模／结构调整是否符合任务方向。
3. 确认可接受的版本后，再按要求进行四次正式模型试跑和难度校准。

### English summary

Three separately revised v2 tasks now have executable public-input reference solvers. The recorded Docker/Harbor run produced reward 1 for every Oracle trial and reward 0 for every NOP trial, with no exceptions. Original v1 difficulty results do not transfer to these revised tasks. This is a review package for correctness and reproducibility; formal model difficulty and customer acceptance remain unestablished.

