# PairShare 2.0 · 线性秘密分享中的稀疏乘积重构

[直接下载盲测包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/pairshare-v2/PairShare_2.0_Blind.zip) · [English task](public/TASK.md) · [判题源码](public/check.py) · [复核脚本](verify.py) · [逐场数据](STATUS.json)

**只让 136 人回传局部乘积，能否准确还原两项秘密的乘积？** 这道合成题给出 6,143 名参与者的两套线性编码。求解者要选出参与者和固定权重，保证对所有输入都成立。题目考查多方计算中的重构步骤，不评估完整协议的隐私保证。

## Oracle 已开源

[下载完整复现包（含答案）](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/pairshare-v2/PairShare_2.0_Oracle.zip) · [求解源码](reference/solve.py) · [中文数学推导](reference/SOLUTION_CN.md) · [136 人及权重](validation/oracle_answer.json) · [生成器](reference/generate.py) · [复验记录](validation/oracle_replays.json)

**解法与答案在三次盲测结束后公开。** 如果要独立试做，请直接下载上方的盲测包。后续联网试跑可能检索到解法，应与原始盲测分开统计。

### 从公开矩阵算出答案

进入本目录，或解压完整复现包后进入 `pairshare-v2`。建议使用 Python 3.12，在虚拟环境内安装记录的 NumPy 版本。若已安装所需依赖，可直接运行后两行。

```bash
python3 -m pip install -r requirements.txt
python3 -B reference/solve.py public/instance.json answer.json
python3 -B public/check.py public/instance.json answer.json
```

预期结果为 `ok=true`、`support=136`、`mismatches=0`。求解脚本只读取公开矩阵。它利用了这个题族的分组方式和原始行序，求解时不读取生成种子、参考答案或模型提交。此解证明 136 人可行，尚未证明全局最优。

### 可复现的检查

| 命令 | 检查内容 | 环境 |
|---|---|---|
| `python3 -B verify.py` | 核对文件、判定参考答案、重算三场成绩和额外候选的秩 | Python 3.10+ 标准库 |
| `python3 -B verify.py --oracle` | 另在临时目录只用公开数据重跑求解脚本，核对答案哈希并用第二套判题器复核 | 推荐 Python 3.12 和 NumPy 2.3.5 |
| `python3 -B verify.py --full` | 再运行 38 项判题对照、12 种布局、3 组保留结构的变换及 10 个新实例 | Linux、Python 3.11+ 和 NumPy 2.3.5 |

完整复验会在临时目录中用[原种子](reference/seed.txt)和生成器还原数据，核对公开输入。重建实例和求解是两步独立操作。复验不需要再次调用模型。历史测速来自原始运行，复跑秒数视硬件而定。

## 组织盲测

只把 [PairShare_2.0_Blind.zip](PairShare_2.0_Blind.zip) 解压到求解者的空目录。里面只有英文题面、公开数据和标准库判题器。不要向求解者提供本仓库、复现包或可检索答案的联网环境。题面已给出小规模示例。

在解压目录中运行以下命令检查选手提交的 `answer.json`。

```bash
python3 public/check.py public/instance.json answer.json
```

## 数学条件

在模 1,000,003 的有限域上，两张公开矩阵各有 6,144 行、16 列。第 0 行定义目标，不能作为参与者。第 i 人持有两个线性函数值，只返回它们的乘积。选择最多 136 个非零权重，使下式对任意 16 维列向量 x、y 成立。

$$
\sum_{i=1}^{6143} w_i (A_i x)(B_i y)=(A_0 x)(B_0 y).
$$

依次代入标准基向量，得到 16 × 16 个系数等式。判题器直接用整数取模核验全部 256 项。重复编号先合并，零权重不占名额。任何满足全部等式及人数上限的答案都通过，无须证明全局最优。

## 本地盲测结果

2026 年 12 月 15 日，同一冻结输入，指定 GPT-6.3 Astra / max。每场使用全新上下文和独立工作目录，限时 60 分钟，分配 2 个逻辑 CPU，每进程地址空间上限 2 GiB。

| 提交 | 用时 | 参与人数 | 不成立的等式 | 结果 |
|---|---:|---:|---:|---|
| 参考程序 | 0.65 秒 | 136 | 0 | 通过 |
| [R1](results/r1.json) | 55 分 06 秒 | 253 | 0 | 超出 117 人 |
| [R2](results/r2.json) | 59 分 15 秒 | 253 | 0 | 超出 117 人 |
| [R3](results/r3.json) | 59 分 37 秒 | 253 | 0 | 超出 117 人 |

**正式版 0/3 通过，观测 pass@3 = 0。** 三份名单两两重合 14、8、13 人。R2 还留下了[恰好 136 人的候选](results/r2_budget.json)，有 118 条等式不成立。这组外积展平后秩为 136，加入目标行后升至 137，因此仅调整权重也无法满足要求。该候选属于 R2，不另计一场。

参考程序从公开输入求得答案，使用了这个题族的分组结构。另有 3 组保留结构的变换及 10 个新实例通过参考复验。1.0 开发版三场均解出，因编码、实例及模型配置不同而单列。

R1 判题完成后，平台曾中断会话总结。原会话在原时限内确认提交，失败原因是人数超限。各场共享主机，依靠独立目录和协作约定隔离。结果属于本地试验，无供应商签名或 Brix 官方验收回执。三次结果不能推断未来成功率为零。

## 证据与授权

[完整判题对照](validation/checker_controls.json) · [布局诊断](validation/layout_scan.json) · [发布清单](SHA256SUMS) · [答案公开前的题目版本](https://github.com/Chenxiao-Tian/brix-coding-pilot/tree/2c36c765c93bb3479969967237f890c5ac48d292/pairshare-v2)

公开脚本可以复核已提交的答案和重跑参考程序。模型配置与时间取自原始记录，完整命令日志另存以避免公开本机路径。复现包内清单覆盖解压后的文件，仓库清单另含复现包本身。

本目录原创代码及配套文档使用 [MIT 许可](LICENSE)。
