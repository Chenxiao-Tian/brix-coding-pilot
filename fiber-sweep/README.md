# Fiber Sweep · 光纤链路反演与宽带均衡

[中文题面 PDF](Fiber_Sweep_CN.pdf) · [English specification](instruction.md) · [无答案盲测包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/fiber-sweep/Fiber_Sweep_Blind.zip) · [开源评分器](tests/check.py) · [四场记录与哈希](STATUS.json)

**FSW-02** 要求你为一台相干光接收机选定工作延迟。在每个候选延迟下，接收机都只能使用一套固定的九抽头 2×2 复数均衡器，覆盖三个热状态和两个连续频带。

- 从 9,100 条平方对比度记录中恢复 24 段双折射光纤的有向轴、仪器标定和 426 处异常读数。
- 从 140 条控制器校验读数中恢复 72 个微调码，定位 29 条错误读数。修正后的相位直接进入光学传输模型。
- 给出 12 个差分群时延极值。对三个候选延迟分别提交可行滤波器和下界证书。每组上界与下界之差不得超过 0.00002，最终选定方案的上界须严格低于其他方案的下界。

这是原创合成实验。英文题面定义数值和格式约定，中文题面提供光纤顺序、控制器排布和频带图。交给求解者的材料仅需 [盲测包](Fiber_Sweep_Blind.zip)，解压后按 `START.md` 操作。每场使用全新工作目录。唯一计分文件为 `/app/output/result.json`。

## FSW-02 本地盲测

| 场次 | 得分 | 评分器首次拒绝原因 |
| --- | ---: | --- |
| 1 | 0 | 只交了 4 个标定字段，缺少有序链路、热控表和均衡器等结果 |
| 2 | 0 | 保留测量的最大绝对残差为 1.07920106 |
| 3 | 0 | 同一残差为 0.613694223 |
| 4 | 0 | 同一残差为 0.809922954 |

保留测量的残差上限为 0.000002。第 2 至 4 场的热控表也未恢复。可执行参考解得 1 分，空提交得 0 分。53 项评分回归测试全部符合预期，另有 64 组重新生成的遥测样本全部恢复。两组软件测试均未计入模型成绩。

四场使用 GPT-6 Astra 的全新 Codex Work Mode 子会话，未继承出题记录，共享主机、分目录作答。每场上限 3,600 秒，均提前交卷。按启动顺序，前三场 0/3 解出，全部 0/4 解出。按 1 − C(n−c,k)/C(n,k) 计算，**样本 pass@1 至 pass@4 均为 0**。这四次结果无法证明将来的解出概率为零。Docker 镜像和官方 Harbor 运行器复测待完成，尚无采购方验收结论。

初版 FSW-01 已有三份通过的提交，另一场停止后不计分。加入热控恢复并冻结 FSW-02 后重新启动四场，没有合并两个版本的结果。

## Reproduce the public checks

From the repository root on Linux with Python 3.12, use the following commands.

```bash
cd fiber-sweep
sha256sum -c SHA256SUMS
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python3 tests/check.py /path/to/result.json
```

The checker prints JSON and exits 0 on acceptance or 1 on a rejected submission. Alternatively, run `bash tests/test.sh /path/to/result.json /tmp/fiber-grade` and read the reward file. Internal checker faults are reported separately. The script parses data only and never executes a submitted program.

The verifier propagates the polarimeter recursion, evaluates all controller rows in exact integers and constructs the channel from the submitted parameters. For differential delay and peak loss it bounds the interpolation error on each interval using second derivatives. Weighted regularized least squares verifies the lower bounds independently of the submitted taps. Numerical checks use binary64. Enclosure widths and acceptance tolerances appear in the English specification.

The [task configuration](task.toml) declares a separate offline verifier with its own copy of the inputs. Keep the verification directory out of the solver workspace. The [general QC checklist](general-qc.toml) separates calibration, grading and deployment checks. The reference solution, telemetry generator, model submissions and reviewer report are held separately for independent evaluation. Only the review distribution supports an oracle run.

## Origin and license

The instrument, controller and all measurements are synthetic. This task was developed independently for this project. Background reading includes [PMD fundamentals](https://pmc.ncbi.nlm.nih.gov/articles/PMC34323/) and [PMD emulation and inversion](https://opg.optica.org/jlt/abstract.cfm?uri=jlt-21-2-482).

The original code in this directory is released under the [MIT License](LICENSE). This grant is scoped to Fiber Sweep and leaves other repository terms unchanged.
