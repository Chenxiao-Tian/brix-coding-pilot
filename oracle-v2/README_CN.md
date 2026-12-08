# 三题参考解与 Harbor 修订包 v2

**已完成 Harbor 容器验证：三题 Oracle 得分均为 1，三题 NOP 得分均为 0，六次均无异常。** [Alex 评审总览](README.md) · [实际运行](https://github.com/Chenxiao-Tian/brix-coding-pilot/actions/runs/47966304995) · [原始证据归档](validation/harbor-run-47966304995/README.md)。首次被测提交为 `b282ce0f987fe330249510a789d2d1ce08ab197e`。

这份交付新增三个**单独标记的 v2**，不声称解出了原始 v1 随机大规模实例。原 v1 的题面、实例和三次内部失败记录均不能作为新版难度证据。本包解决的是“给出可复跑的真实计算参考实现”的交付缺口；Brix 的四次正式模型试跑和任务类型接受仍未完成。

## 版本变化

| 任务 | 原 v1 | 新 v2 | 参考解 |
|---|---|---|---|
| 子集和 | 512 个 512 位整数选 256 个 | 44 个 512 位整数选 22 个 | C++ 精确折半搜索，模 2^64 仅筛选，完整整数和最终核验 |
| MinRank | 128 阶、512 系数、秩不超过 64，近随机系数矩阵 | 保持维数与秩门槛，新增明确公开的共享像空间保证 | 恢复共同像空间，计算商映射核，解 GF(2) 线性约束 |
| Clique32 | 16,384 顶点，要求 32 团 | 1,024 顶点，要求仍为 32 团 | 位集分支搜索与贪心着色上界 |

三套求解器都只读取公开输入；生成器、构造种子、参考答案、运行证据不进入 agent 镜像。参考解目录由 Harbor 的 Oracle 单独注入。验证器使用独立镜像中的原始数据，只读取 `/app/answer.json`；不执行候选代码，不联网，使用精确整数／GF(2)／邻接关系判定。agent 环境当前允许联网；这里的无网络限制仅指 verifier。后续盲测需隔离已公开的参考材料。

## 正式复跑

需要 Docker、Python 3.12 和 `harbor==0.28.0`。在本目录执行：

```bash
harbor run -p tasks -a oracle -n 1 --jobs-dir validation/harbor --job-name oracle
python3 check_harbor_results.py validation/harbor/oracle --expected 1 --count 3
harbor run -p tasks -a nop -n 1 --jobs-dir validation/harbor --job-name nop
python3 check_harbor_results.py validation/harbor/nop --expected 0 --count 3
```

Oracle 必须三个 reward 都为 1；NOP 必须三个 reward 都为 0。实际执行状态以 `STATUS.json` 和 `validation/` 中本次记录为准。任务中的早先本地记录保留自己的时间和验证范围，不能将它们改称 Harbor 执行。

没有 Docker 时可运行标准库本地复核，但它不等于容器／Harbor 验证：

```bash
python3 local_recheck.py --output ../../oracle-v2-local-review.json
```

子集和额外需要支持 C++20 的 g++。容器构建时安装编译器；测试阶段不安装依赖。正式容器数据与测试数据逐文件 SHA-256 相同，见每题 `tests/verification.json`。

## 逐题说明

- [子集和中文解法](tasks/subset-sum-v2/README_CN.md)
- [MinRank 中文解法](tasks/minrank-v2/README_CN.md)
- [Clique32 中文解法](tasks/clique32-v2/README_CN.md)

## 仍须完成的客户验收

本包不宣称保留原版三次失败的难度。每题需重新使用客户指定模型及官方 harness 实跑四次，保存真实轨迹、通过率和失败原因，并完成科研工作流适配与人工质量审核。通过 Oracle 是必要条件，不能单独证明样题满足采购要求。
