# Thermal Weave · 芯片散热网络反演与冷却布局

[中文题面](Thermal_Weave_CN.pdf) · [English specification](instruction.md) · [下载盲测包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/thermal-weave/Thermal_Weave_Blind.zip) · [公开评分器](tests/check.py) · [逐场结果与校验值](STATUS.json)

一块 24 × 24 节点散热片的周边记录仪丢失了大部分通道标签。你要从虚拟标定台保存的四份数据中恢复网络，决定 36 条冷却支路装在哪里，再预测周期负载下的温升。标定、设计、动态计算必须使用同一张网络。

1. 从六组缺少对角线、每四路共享方差设置的校准测量恢复 96 × 96 的串扰矩阵，逐项匹配 27,360 个只保留低 12 位的计数。结合浮动热浴下的热流协方差及固定热浴时的 96 个读数，恢复 96 个通道的物理端口、增益码、公共噪声码和 1,200 条整数热导。
2. 每组二选一，恰好 18 组选择第二个位置。在 9,075,135,300 种可行布局上最小化四种工况中的最坏热柔度，用至多 2,000 个叶节点证明最优性。
3. 求四阶段周期解、40 个采样时刻中的热点、传感器读数及其对全部热导的导数。需要考虑热导变化对周期初值的影响。

**组织盲测时只发 [Thermal_Weave_Blind.zip](Thermal_Weave_Blind.zip)。** 解压后按 START.md 准备全新工作区。英文题面规定全部数值和格式。唯一计分文件是 `/app/output/result.json`。本目录公开评分器，参考解源码、生成器、原始提交和评审报告单独保留。

## TW-05 本地盲测结果

四个独立启动的 GPT-6 Astra 会话都提交了 JSON。前三场解出 **0/3**，四场合计 **0/4**，未剔除任何一场。参考解只读取公开输入，得 1 分，缺失提交得 0 分。所有测试均采用二元评分。

场次按启动顺序列示。评分器在首次不合格时停止。另行对比正确项数仅用于定位误差。

| 场次 | 得分 | 正确串扰码 / 9,216 | 不匹配计数 / 27,360 | 正确热导 / 1,200 | 首项失败与归因 |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 0 | 136 | 27,352 | 49 | 对增益与热导做了近似拟合，但未恢复非对角串扰码。 |
| 2 | 0 | 9,216 | 0 | 45 | 串扰码正确。端口恢复 84/96，热导有误。热浴读数最大偏差为 0.20257 W。 |
| 3 | 0 | 9,216 | 0 | 1,200 | 网络、布局和周期解正确。286 个证明叶节点中有 7 个的权重超出 [0,1]，修正副本得 1 分。 |
| 4 | 0 | 136 | 27,352 | 48 | 以标称网络计算布局和周期响应，纯对角串扰矩阵无法重现计数。 |

第 2 场恢复了全部串扰码、增益与公共噪声码，36 个位置也选对了。但有 12 个端口分配错误，1,200 条热导只恢复了 45 条。

**第 3 场接近通过。** 它的热导、最优布局、热柔度和周期解均正确。题面要求每个权重在 [0,1] 内，1e-8 仅用于权重和。共有六个权重为负，最小值为 −9.45429047e−8，另一个权重为 1.0000000000000002。负权重不能保证加权下界有效。把这七组权重在临时副本中截到 [0,1] 并重新归一化，完整评分变为 1。原文件与原分未改。这一结果说明模型已经完成主要科学计算，难度判断对证书合规要求敏感。

完整评审包另存了每场的热导分区统计，以及在各自提交的网络上单独复核布局与周期解的结果。这些诊断不改变评分。未发现环境或评分器造成的失败。

四场使用相同的英文题面和四份输入，在 Codex Work Mode 中使用全新会话、独立工作目录和独立数据副本，共享 Linux 主机。每场上限 60 分钟，均在时限内交卷。按 1 − C(n−c,k)/C(n,k) 计算，n=4、c=0，样本 pass@1、pass@2、pass@3、pass@4 均为 0。四场样本不能确定未来解出概率。

**复测范围。** 推理强度采用平台默认值，未独立确认 max。文件访问和联网范围依靠作答指令约束，未做容器级隔离。正式配置允许 8 小时，Docker 构建、官方 Harbor 复测与采购方验收尚未完成。

### 开发过程

- TW-01 直接测量热流协方差，四场结果为 `[0, 0, 1, 0]`，样本 pass@3 为 0.75。
- TW-02 增加串扰与完整有符号计数，四场结果为 `[0, 1, 0, 0]`，样本 pass@3 为 0.75。
- TW-03 采用 18 位回绕计数并引入浮动和固定热浴，四场结果为 `[0, 0, 1, 0]`，样本 pass@3 为 0.75。
- TW-04 采用 12 位计数和逐通道独立的校准权重，四场结果为 `[0, 1, 0, 0]`，样本 pass@3 为 0.75。

TW-05 校准板只记录低 12 位，第二档每四个相邻通道共用一个方差设置。相同权重使得单独识别通道更困难。每次改题均重新冻结数据并启动四个新会话。此前的成功提交和试验记录单独留存，成绩分版报告。这是经过难度筛选的单个案例。

参考解另通过 49 项评分器检查、6 项串扰测试、50 项证书测试及 16 组正反演回测。软件检查和重复评分不计入模型作答次数。

## Reproduce the public checks

On Linux with Python 3.12, start from the task directory. Put the submitted JSON in a separate folder and replace the example path with its actual location.

```bash
sha256sum -c SHA256SUMS
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
bash tests/test.sh /path/to/result.json /tmp/tw-grade
cat /tmp/tw-grade/reward.txt
```

The wrapper records diagnostics and a binary score. A wrapper exit code of 2 signals a checker error. For a direct check, use `OPENBLAS_NUM_THREADS=1 python3 tests/check.py /path/to/result.json`. The direct check exits 0 on acceptance and 1 on a rejected submission. Only a data file with the prescribed eight keys is graded. Submitted code is never run.

## What the verifier establishes

| Component | Independent evidence | Absolute tolerance and rationale |
| --- | --- | --- |
| Recorder crosstalk | Validate the 96 by 96 integer grid, reconstruct the 27,360 dither changes modulo 4,096, and undo the main mixing using exact integer residuals. | The 12-bit words and the two-sided integer matrix product are exact. The 84-place latent covariance must be symmetric. |
| Shared bath | With the bath fixed, solve the 576-node grounded network. Compare the 96 auxiliary means after applying the candidate channel map, gains and electronics. Impose zero net bath flow for the main experiment. | 1e-70 W for the auxiliary means. The synthetic archive has 84 places and the reference discrepancy stays below 5e-85 W. |
| Instrument and network | Check all integer domains, two channel anchors, gain reference and corner convention. Assemble a fresh network, solve all port load cases by banded elimination with 100-digit decimal arithmetic, then compare the 4,656 distinct latent covariance entries. | 1e-70 W² allows fourteen decimal orders of margin above the last printed place of the synthetic population data. The check is a consistency test for a discrete inverse problem. It would be inappropriate for finite noisy samples. |
| Robust design | Recompute all four compliances on the full network. Parse both children of every branch. Resolve quota feasibility on every path, enforce the leaf limit and independently minimize each affine lower bound on its quota slice. Cross-check the weakest bound on the full system. | 2e-7 mW·K for each loss and for the optimality gap, with 1e-8 for the weight sum before normalization. This allows optimization error large compared with the observed roundoff. The proof is numerical to that tolerance. |
| Dynamics | Reassemble four independent stage operators. Solve the coupled periodic system using augmented matrix exponentials and check all 2,304 end temperatures, the sensor and the sample peak. | 1e-9 K for values, exact sample and node with the 1e-10 K tie rule. The independent periodic calculations agree within 5e-15 K on the reference. |
| Derivatives | Use adjoint Fréchet derivatives of the augmented exponentials and the full periodic boundary equations. Compare all 1,200 entries, including the 96 perimeter legs. | 1e-11 K²/W, above both the observed solver disagreement and the error in four additional five-point finite differences. |

The verifier contains no stored target network, optimal layout, gradient or generator seed. It accepts any reconstruction and certificate meeting the written conditions. The [task configuration](task.toml) separates the offline grader and its own copy of the fixture. The [general QC checklist](general-qc.toml) is shared across tasks. The table above records task-specific grading rules.

## Scientific context and origin

This is an original synthetic problem. A switched workload on a thermal resistance and capacitance network motivates the design decision. The high-precision covariance is a virtual calibration that deliberately separates identifiability from sampling error. The numbers are generated for this exercise and carry no hardware qualification or safety claim. No TBS or Terminal-Bench exercise was used as a template for the problem or data.

Background reading covers [thermal modeling in HotSpot](https://lava.cs.virginia.edu/hotspot/), [recovering conductances on a grid](https://epubs.siam.org/doi/10.1137/0150055) and [circular planar resistor networks](https://www.sciencedirect.com/science/article/pii/S0024379598100873). These references provide scientific context. The input data, task and original implementation were created for this project. The [MIT license](LICENSE) in this directory applies to these original materials. Other directories retain their existing terms.
