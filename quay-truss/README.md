# Quay Truss · 铁路桁架桥损伤识别与加固决策

[中文题面 PDF](Quay_Truss_CN.pdf) · [English task](instruction.md) · [下载无答案盲测包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/quay-truss/Quay_Truss_Blind.zip) · [开源验证器](tests/check.py) · [逐场结果](STATUS.json)

一座 54 米铁路桥的试验档案丢失了激振记录、通道表和频点标签。你需要从 12 份互谱恢复损伤与仪器参数，随后计算两列车队在 7 个运营工况下的连续轴力包络，选定加固方案，并对全部 **16,777,216** 种订单给出可复核的最优性证明。

The QTR-03 challenge combines an inverse vibration problem, continuous moving-load analysis and discrete shakedown design. The bridge has 38 nodes, 91 bars and 18 instrumented stations. All inputs are synthetic. The English specification defines the numerical contract. This simplified model is for benchmarking only.

## 独立盲测

只向求解者提供 [盲测 ZIP](Quay_Truss_Blind.zip)。其中包含中英文题面、构建环境、四份固定输入和校验和。每次在新目录中运行，按包内 `START.md` 操作。正式计分文件为 `/app/output/result.json`。验证器、评审资料和历史尝试留在求解环境之外。

## Run the public verifier

From the repository root with Python 3.12 installed, run the following commands. Replace the final argument with the path to the submission.

```bash
cd quay-truss
sha256sum -c SHA256SUMS
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python3 tests/check.py /path/to/result.json
```

The command prints one JSON report. A passing file receives `reward=1` and exit status 0. A rejected file receives `reward=0` and exit status 1. For the Harbor-style shell wrapper, use `bash tests/test.sh /path/to/result.json /tmp/quay-grade` and read `/tmp/quay-grade/reward.txt`. The wrapper accepts a path to an output artifact only. It never runs the candidate's code.

The checker rebuilds the sensor transfer and compares the measured and reconstructed subspaces at each tone. It uses a flexibility formulation and adaptive Bernstein subdivision to check every live-force envelope. It then verifies equilibrium, capacity limits and the submitted dual upper bounds over the full order book. The proof must close the gap to within 0.000002. The checker contains no saved answer or target factor. The reviewer version also checks the independent reference objective.

The [task configuration](task.toml) uses separate agent and offline verifier environments. Both copies of the input data have identical bytes. The public release omits the oracle and past submissions to preserve blind evaluation. The `oracle` agent requires the separately held review package.

## 本地实测

| 项目 | 结果 |
| --- | --- |
| 参考解与空提交 | 1 和 0 |
| GPT-6 Astra 四次独立提交 | 0、0、0、0 |
| 前三次解出数 | 0 / 3 |
| 四次样本估计的 pass@1 至 pass@4 | 均为 0 |
| 第 1、3 次失败 | 接线映射使一个测站失去两路有效观测 |
| 第 2、4 次失败 | 重建的传递子空间无法解释观测互谱 |

每次使用独立的 Codex Work Mode 会话与输入副本，共享计算主机，每次上限 3,600 秒。开发阶段 QTR-01 有 3 次成功、1 次中止，QTR-02 有 1 次成功。上表只统计 QTR-03。四次样本不能证明真实成功概率为零。对照组、逐次诊断和提交哈希见 [STATUS.json](STATUS.json)。目前未完成官方 Harbor 容器及模型运行器复测，也没有正式采购验收结论。

## Data and license

The case was generated for this project. The [quality checklist](general-qc.toml) documents the evaluation criteria. Method references include [output-only vibration analysis](https://doi.org/10.1088/0964-1726/10/3/303) and [truss shakedown design](https://doi.org/10.1093/jcde/qwac022).

The original code in this directory is released under the [MIT License](LICENSE). This license is scoped to Quay Truss and does not change the terms of other projects in the repository.
