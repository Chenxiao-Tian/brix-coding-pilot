# Brix 科研计算十题合集

2026 年 12 月 19 日 · 4 批 · 10 道独立 Python 任务

[十题下载 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/science-10/Brix_Science_10_Questions.zip) · [英文题册 PDF](Brix_Science_10_EN.pdf) · [第四批三题 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/science-10/Brix_Batch4_Questions.zip) · [第四批英文题面](Brix_Batch4_Questions_EN.pdf) · [第四批中文质检报告](Brix_Batch4_Validation_Public_CN.pdf)

点击英文题名查看题面。每个目录包含合成输入和 Dockerfile。第 08–10 题为本次新增。压缩包只提供公开材料，便于独立盲测。

## 第四批盲测结果

| 任务 | GPT-6.3 Astra Max | GPT-6.2 Astra Max | 6 场作答用时中位数 |
|---|---:|---:|---:|
| 拉索加载 | 3/3 | 3/3 | 164 秒 |
| 光学反演 | 3/3 | 3/3 | 217 秒 |
| 铁路连通性 | 3/3 | 3/3 | 122 秒 |

每题以六场中至少通过一场为达标。三道题的参考解均得 1，空提交均得 0。18 份锁定程序在扩展输入和边界输入上的 36 次复测均通过。模型作答统计仅覆盖上述 Astra 本地替代测试。Neon 与 Opus 5.5 的原生测评尚未运行。

## 题目目录

| 序号 | 批次 | 题名 | English brief | 公开输入 |
|---|---|---|---|---|
| 01 | 1 | 街道遮阴降温效应 | [Does temporary shade cool the street?](canopy-audit/instruction.md) | [data](canopy-audit/environment/data/) |
| 02 | 1 | 光谱仪漂移校准 | [A doublet in a drifting spectrograph](spectral-drift/instruction.md) | [data](spectral-drift/environment/data/) |
| 03 | 2 | 微电网停电调度 | [Dispatch after the intertie opens](island-reserve/instruction.md) | [data](island-reserve/environment/data/) |
| 04 | 2 | 圆柱格网闭环计数 | [Do two probes see the same loop?](loop-sectors/instruction.md) | [data](loop-sectors/environment/data/) |
| 05 | 3 | 地震台阵余震定位 | [Relocate an aftershock from reused phase picks](quake-array/instruction.md) | [data](quake-array/environment/data/) |
| 06 | 3 | 反向环流示踪剂反演 | [Dye recovery under reversing circulation](tracer-pulse/instruction.md) | [data](tracer-pulse/environment/data/) |
| 07 | 3 | 食双星光变时序 | [The eclipse train in the observing gaps](occultation-path/instruction.md) | [data](occultation-path/environment/data/) |
| 08 | 4 | 拉索结构加载与卸载 | [Proof loading a cable-supported span](cable-span/instruction.md) | [data](cable-span/environment/data/) |
| 09 | 4 | 光学相位屏反演 | [Wavefront recovery from phase diversity](phase-screen/instruction.md) | [data](phase-screen/environment/data/) |
| 10 | 4 | 铁路走廊可靠性 | [Storm damage on a three-track railway](rail-reliability/instruction.md) | [data](rail-reliability/environment/data/) |

## Running a task

Use Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Read the matching instruction.md before writing your solution. From a task directory containing your submit.py, use a new output directory.

    mkdir output
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -B submit.py environment/data output

The program reads from its first argument and writes result.json in the directory given by the second. Evaluation uses the same program on fresh inputs. The environment folder is the Docker build context. The Markdown and input files are authoritative for the task. File checksums are listed in SHA256SUMS.
