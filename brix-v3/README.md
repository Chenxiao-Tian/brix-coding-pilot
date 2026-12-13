# Brix Coding Pilot · v3

2026-12-13 · 三道题均有可执行的 Oracle 解。在三份固定输入上分别进行三次独立盲测，三题的内部 Pass@3 均为 0。

[还原无答案盲测包（59.6 MiB）](#如何安排独立复测) · [阅读三页复测报告](Brix_v3_Pass3.pdf) · [逐场数据](STATUS.json) · [文件校验和](SHA256SUMS)

## 题面与实测结果

| 题面 | 判定要求 | Oracle 实测 | 三场最终提交 | 内部 Pass@3 |
|---|---|---|---|---|
| [Subset Sum v3.2](statements/subset-sum-v3.2.md) | 从 8,192 项中选 160 项，整数和精确等于目标 | 误差 0 | 绝对误差位长分别为 1,646、1,648、1,633 | 0 |
| [MinRank v3.8](statements/minrank-v3.8.md) | 选取 121 个二元系数，使矩阵在 GF(2) 上的秩不超过 87 | 秩 87 | 三份不同的系数向量，秩均为 251 | 0 |
| [Clique32 v3.2](statements/clique32-v3.2.md) | 在 21,760 个顶点中找出至少 32 个两两相邻的顶点 | 32 个顶点，496 对边全部成立 | 分别为 28、22、21 个顶点的团 | 0 |

## 如何安排独立复测

原始盲测包在 [large_files](large_files) 中分成 8 份。克隆仓库后，在根目录运行 `python3 brix-v3/restore_artifacts.py` 即可还原并校验原 ZIP。需要 Python 3.8 或更高版本。

在 Linux 上可以按下面的步骤完成全套文件校验与解压。

```bash
cd brix-v3
sha256sum -c SHA256SUMS
python3 restore_artifacts.py
unzip -q Brix_v3_Blind.zip -d candidate
(cd candidate && sha256sum -c SHA256SUMS)
```

每场只提供对应题目的 `instruction.md` 与 `environment/data/`，分别只读挂载至 `/app/instruction.md` 和 `/app/data/`。允许求解者将答案写入 `/app/answer.json`。每题使用三个相互独立的全新工作目录和会话。报告、历史版本和本仓库的其他文件应留在评测环境之外。

## 评测范围

调度时指定 `gpt-6.3-astra`、`reasoning_effort=max`、`fork_turns=none`，每场最多 3,600 秒。每场分配两个逻辑 CPU，每进程地址空间上限为 2 GiB。计时从首条命令开始，到末条命令结束。报告列出每次提交的独立复核结果。

每个版本恰有三场有效尝试。任意一场解出即淘汰该版本。开发中 MinRank v3.5、v3.6、v3.7 分别被解出 3、2、1 次。另有两场平台中断，均已排除并以新会话补跑。所有版本合计 18 场有效尝试，其中入选版本占 9 场。

本次内部复测没有供应商签名或 Brix 官方 Harbor 回执。结果限于上述固定输入及预算。可执行 Oracle、独立评分器、生成器、原始答案和命令记录已另行打包，仅供评审。
