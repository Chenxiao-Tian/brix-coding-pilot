# Brix 科研计算试题 · 2026 年 12 月 18 日

共四道独立试题，使用合成数据。每道题的英文题面规定输入格式、计算要求和评分标准。

| 批次 | 题目 | 领域 | 任务 | 数据 |
|---|---|---|---|---|
| 1 | [街道遮阴的降温效应](canopy-audit/instruction.md) | 地球科学 | 审计传感器记录，估算降温幅度，并根据实际随机分配规则检验效应。 | [样例](canopy-audit/environment/data/) |
| 1 | [光谱仪漂移校准](spectral-drift/instruction.md) | 物理科学 | 用参考谱线校准仪器，验证留出观测，并估算双线间距变化及其不确定性。 | [样例](spectral-drift/environment/data/) |
| 2 | [孤岛微电网调度](island-reserve/instruction.md) | 工程 | 在八小时停电情景树上安排发电和储能，权衡成本与尾部风险，计算所有最优策略的数量。 | [样例](island-reserve/environment/data/) |
| 2 | [圆柱格网闭环计数](loop-sectors/instruction.md) | 数学科学 | 判断两个探针是否位于同一条闭环，按穿越接缝的奇偶性精确计算各类配置的权重。 | [样例](loop-sectors/environment/data/) |

[下载四道题的完整题面、样例数据和运行环境（ZIP）](Brix_Science_4_Questions.zip?raw=true)

## 本地试跑

每道题的目录中包含英文题面、公开数据和 Dockerfile。使用 Python 3.12、NumPy 2.3.5 和 SciPy 1.17.0。进入任意题目目录，将自己的解答保存为 `submit.py`，用一个空目录接收输出。

```bash
mkdir -p output
python -I -B submit.py environment/data output
```

输出应为 `output/result.json`。正式提交时只转交程序文件。完整的输入输出约定见各题题面。
