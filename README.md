# Brix Coding Pilot

## 药物发现 01 · 卡马西平共晶的取样稳定性 · 2026 年 12 月 21 日

三种共晶、两次常规取样。分析组还能否多取 5.00 mL 留作复测？这道公开样题提供论文数据、试验条件和可逐项核对的 JSON 参考结果。

[样题与出处](drug-discovery/cbz-cocrystal/) · [盲测 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/drug-discovery/cbz-cocrystal/CBZ_Blind.zip) · [盲测纯文本](drug-discovery/cbz-cocrystal/CBZ_Blind.txt) · [含答案审阅稿](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/drug-discovery/cbz-cocrystal/CBZ_Review.zip)

## 科研计算十题合集 · 2026 年 12 月 19 日

[十题目录与公开数据](science-10/) · [下载十题 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/science-10/Brix_Science_10_Questions.zip) · [英文题册](science-10/Brix_Science_10_EN.pdf) · [第四批中文质检报告](science-10/Brix_Batch4_Validation_Public_CN.pdf)

第四批新增拉索加载、光学相位屏反演和铁路连通性三题。GPT-6.3 Astra Max 与 GPT-6.2 Astra Max 每题各独立作答 3 次，第四批通过 18/18 场，第三、四批合计通过 36/36 场。以上为本地替代测试，未使用 Neon 和 Opus 5.5 的原生工具。

## Tessera 14 v7 · 密码学与一次性认证标签 · 2026-12-17

给定 16,383 对没有标注点对应关系的平面，构造一组两两独立的标签映射。**GPT-6.3 Astra / max 本地盲测 0/3 通过，单题实测 pass@3 = 0。** Oracle 含编译和判题用时 15.28 秒，独立复核全部 134,209,536 个消息对。

[题目与实测](tessera14-v7/README.md) · [无答案盲测包](tessera14-v7/blind/Tessera14_v7_Blind.zip) · [Oracle 解法](tessera14-v7/oracle/SOLUTION.md) · [Oracle 完整包](tessera14-v7/oracle/Tessera14_v7_Oracle.zip) · [中文评测报告](tessera14-v7/Tessera14_v7_Report_CN.pdf)

## Echo Aperture 509 v3 · 相控阵与射频工程 · 2026-12-17

从成对扫频的功率差恢复 26 个阵列单元和 95,416 条延迟路径，再证明同一套幅度设置在 81 种工况与失效组合下接近最优。**GPT-6.3 Astra / max 本地三场有效盲测 0/3 通过，单题实测 pass@3 = 0。** 最佳提交匹配相位板 5,118 / 18,000 帧。Oracle 完整通过，复跑含判题 65.46 秒。

[题目与实测](echo-aperture-509-v3/README.md) · [无答案盲测包](echo-aperture-509-v3/blind/EchoAperture509_v3_Blind.zip) · [Oracle 解法](echo-aperture-509-v3/oracle/SOLUTION.md) · [Oracle 完整包](echo-aperture-509-v3/oracle/EchoAperture509_v3_Oracle.zip) · [中文评测报告](echo-aperture-509-v3/EchoAperture509_v3_Report_CN.pdf)

## Shuttle-217 v3 · 密码学与秘密共享 · 2026-12-17

用两张各 3,906 格的表覆盖 23,436 条线性查询。**GPT-6.3 Astra / max 本地三场有效盲测 0/3 通过，单题实测 pass@3 = 0。** 另两场中断未计分，补测提示差异见评测记录。两种 Oracle 解法均覆盖全部查询，附容量最优性证明。

[任务与实测结果](shuttle217-v3/README.md) · [无答案盲测包](shuttle217-v3/blind/Shuttle217_v3_Blind.zip) · [Oracle 解法与复现](shuttle217-v3/oracle/README.md) · [Oracle 完整包](shuttle217-v3/oracle/Shuttle217_v3_Oracle.zip)

## Prism-20 v3 · 密码学与布尔函数 · 2026-12-16

根据 36,000 个指定值构造 20 位输入、10 位输出的向量 Bent 函数。**GPT-6.3 Astra / max 本地盲测 0/3 通过，本题 pass@3 = 0。** 三场均构造出完整划分，最好的一份仍有 14,841 处不匹配。Oracle 仅从公开输入求解，含编译用时 3.36 秒，全部匹配。

[题目与实测结果](prism20-v3/README.md) · [无答案盲测包](prism20-v3/blind/Prism20_v3_Blind.zip) · [Oracle 解法与复现](prism20-v3/oracle/README.md) · [Oracle 完整包](prism20-v3/oracle/Prism20_v3_Oracle.zip)

## PairShare 2.0 · 密码学与多方计算 · 2026-12-15

从 6,143 名参与者中选出最多 136 人，用固定权重精确重构乘积。**GPT-6.3 Astra / max 本地盲测 0/3 通过，样本 pass@3 = 0。** 三份最终答案都满足全部 256 条等式，但均用了 253 人。参考程序用 136 人通过。初版 3/3 通过，已单独列为开发对照。

[任务与结果](pairshare-v2/README.md) · [无答案盲测包](pairshare-v2/PairShare_2.0_Blind.zip) · [Oracle 源码](pairshare-v2/reference/solve.py) · [数学推导](pairshare-v2/reference/SOLUTION_CN.md) · [完整复现包（含答案）](pairshare-v2/PairShare_2.0_Oracle.zip) · [三场记录](pairshare-v2/STATUS.json)

## Thermal Weave · 芯片热管理工程任务 TW-05 · 2026-12-15

从 12 位回绕计数、热流协方差和热浴读数恢复 1,200 条热导，在 9,075,135,300 种冷却布局中证明最优性，再计算周期温升和热导灵敏度。**本地 Oracle 得分 1，GPT-6 Astra 前三场 0/3、全部 0/4 解出，样本 pass@3 为 0。** 第 3 场仅因证明权重越界被拒，修正副本通过。官方 Harbor 复测与采购验收待完成。

[任务与复跑说明](thermal-weave/README.md) · [中文题面](thermal-weave/Thermal_Weave_CN.pdf) · [无答案盲测包](thermal-weave/Thermal_Weave_Blind.zip) · [开源评分器](thermal-weave/tests/check.py) · [逐场记录](thermal-weave/STATUS.json)

## Fiber Sweep · 光通信工程科研任务 FSW-02 · 2026-12-15

从 9,100 条偏振测量和 140 条热控校验读数中恢复 24 段光纤与 72 个微调码，再为三种候选延迟设计均衡器并验证连续频带上的最优性。**本地 Oracle 得分 1，GPT-6 Astra 前三场 0/3、全部 0/4 解出，样本 pass@3 为 0。** 官方 Harbor 复测与采购验收待完成。

[任务与复跑说明](fiber-sweep/README.md) · [中文题面](fiber-sweep/Fiber_Sweep_CN.pdf) · [无答案盲测包](fiber-sweep/Fiber_Sweep_Blind.zip) · [开源评分器](fiber-sweep/tests/check.py) · [逐场结果](fiber-sweep/STATUS.json)

## Quay Truss · 结构工程科研任务 QTR-03 · 2026-12-14

从无标签互谱识别铁路桥损伤，计算移动荷载包络，并在 16,777,216 种加固订单中证明全局最优。**本地参考解得分 1，GPT-6 Astra 四次独立盲测 0/4 解出，样本 pass@3 为 0。** 官方 Harbor 复测与采购验收待完成。

[任务与复跑说明](quay-truss/README.md) · [中文题面](quay-truss/Quay_Truss_CN.pdf) · [无答案盲测包](quay-truss/Quay_Truss_Blind.zip) · [开源验证器](quay-truss/tests/check.py) · [逐场结果](quay-truss/STATUS.json)

## Brix v3 · 2026-12-13

**三道题的可执行 Oracle 均通过。GPT-6.3 Astra / max 内部盲测每题 0/3 解出，逐题 Pass@3 均为 0。** 本轮覆盖 Subset Sum v3.2、MinRank v3.8 和 Clique32 v3.2，每场限时 60 分钟。正式 Brix 验收仍待确认。

[题面与复测说明](brix-v3/README.md) · [无答案盲测包与还原方法](brix-v3/README.md#如何安排独立复测) · [复测报告](brix-v3/Brix_v3_Pass3.pdf) · [逐场数据](brix-v3/STATUS.json)

Oracle 源码与原始日志仅供评审。请仅将盲测包中的对应题目交给求解者。

## Oracle v2 评审入口（2026-12-08）

**三题可执行参考解已在 Harbor 0.28.0 的 Docker 环境完成验证：Oracle 3/3 得分为 1，NOP 3/3 得分为 0，六次均无异常。**

- **[给 Alex 的评审总览：解法、源码与复跑入口](https://github.com/Chenxiao-Tian/brix-coding-pilot/tree/oracle-solutions-v2-20261208/oracle-v2)**
- [PR #1：版本变化与评审讨论](https://github.com/Chenxiao-Tian/brix-coding-pilot/pull/1) · [实际 Harbor 运行](https://github.com/Chenxiao-Tian/brix-coding-pilot/actions/runs/47966304995)
- [永久保存的逐题结果与原始证据](https://github.com/Chenxiao-Tian/brix-coding-pilot/tree/oracle-solutions-v2-20261208/oracle-v2/validation/harbor-run-47966304995)

本次为**单独修订的 v2**：子集和改为 44 选 22，MinRank 增加公开共享像空间保证，Clique32 改为 1,024 顶点。v1 的三次失败记录不适用于 v2；v2 正式模型试跑尚未完成。评审包含参考解及答案，供人工复核；后续难度测评需使用隔离的候选输入。

## 历史记录 · MinRank 与 Clique32 各完成三次内部独立尝试

**2026-12-08：两道不同的新题分别在各自同一冻结实例上完成三个全新求解上下文。每题均为 0 成功 / 3 次失败 / 0 次待定，独立复核与原始记录随各自目录提供，不跨题累加。** 本次发布恢复已有成品并修复大文件交付，没有新增求解尝试，也没有修改冻结题目或原始裁决。

| 任务 | 要求 | 三次已核验的最终结果 | 入口 |
|---|---|---|---|
| Affine MinRank 128 | 寻找 512 位向量，使公开仿射二元矩阵的 GF(2) 秩不超过 64 | 最终秩 121 / 121 / 121，均未通过 | [题目、恢复下载与结果](minrank-v1/README.md) · [中文报告](minrank-v1/RESULTS_CN.md) |
| Explicit Graph Clique32 | 在 16,384 顶点的公开图中找出至少 32 个两两相连的顶点 | 最好已核验团为 20 / 21 / 21 顶点，均未通过 | [题目、恢复下载与结果](clique32-v1/README.md) · [中文报告](clique32-v1/RESULTS_CN.md) |

两题各次原始经过时间预算均为 3,600 秒，具体资源、记录缺口和复核范围见对应报告。这些是已记录条件下的内部实验；后端模型身份、完整 token 预算及正式 Brix/Google 客户验收没有独立认证，正式 pass@3 字段保持 `null`。

大文件以带 SHA-256 的分片保存。克隆后分别运行 `python3 minrank-v1/restore_artifacts.py` 和 `python3 clique32-v1/restore_artifacts.py`，即可重建字节不变的原 Candidate ZIP 以及 Clique32 图文件。新的独立求解只接收相应 Candidate ZIP。两题的参考见证及含答案完整评审包不在本次公开内容中。

## 已完成：固定个数子集和，三次独立尝试均未解出

**2026-12-07：已完成一道不同于整数分解的新题；同一冻结实例的三次全新上下文最终为 0 成功 / 3 失败 / 0 次尝试裁决待定，三份独立复核已完成。** 题目要求从 512 个 512 位正整数中恰好选 256 个，精确命中公开目标；任何正确子集均接受，精确参考解已验证。

- [新题、候选 ZIP 与结果入口](subset-sum-v1/README.md)
- [中文结果与限制](subset-sum-v1/RESULTS_CN.md) · [可复用出题经验](subset-sum-v1/LESSONS_CN.md)
- [机器可读状态](subset-sum-v1/STATUS.json) · [原始最终裁决](subset-sum-v1/results/FINAL_ADJUDICATION.json)

第二次保留一条中断命令的退出记录缺口；独立复核根据后续完整计算、最终提交与精确核验判定整次数学失败，缺口本身不计失败。请求配置为 `gpt-6.2-astra / max`，每次原始 3,600 秒经过时间；本结果尚未获得正式客户运行器或 Brix/Google 接受认证。与上一道整数分解分别达标，不跨题累加失败次数，历史成功保留。

## 上一项达标实例：精确整数分解，三次独立尝试均未解出

**2026-12-07：同一道冻结题目实际完成 3 次独立求解，最终 0 次成功、3 次失败、0 次待定。** 第 1、第 3 次各有一次平台生成中断，随后在同一上下文、原截止时间内恢复并完成提交；报错本身不计数学失败。此处为记录配置下的内部实测，正式 Brix/Google 运行器、预算等价性及客户接受仍未核验。

- [本次任务、完整公开题目包与结果入口](factorization-v1/README.md)
- [中文结果与实际计时](factorization-v1/RESULTS_CN.md) · [机器可读状态](factorization-v1/STATUS.json) · [原始总裁定](factorization-v1/results/FINAL_ADJUDICATION.json)

本次公开题目要求明确算出一个 2048 位整数的任意非平凡因子，完整数学库和公开检查器随包提供。参考因子、严格证书及含答案复核包继续单独交付评审者。此前版本的有效成功全部保留，不跨版本拼接失败次数。

## 2026-12-03 交接（历史）

**SymPy Let v12 与 ContactFlux v11 各一次最终本地筛查均通过冻结评分和独立文件审阅；本轮未证明达到 `pass@3 < 1` 的目标难度。** 两道不同任务分别保留结果，不合并成同一道题的三次试跑。本轮列出的秒数均指程序或评分器的执行测量，不是模型编程时间。

- [本轮中文交接、结果与复跑边界](HANDOFF_CN.md)

## 历史完成：SymPy Let v12 原生库功能

**SymPy v12 的一次全新最终提交已通过冻结评分器六阶段及独立代码审阅，完整评分约 60.133 CPU 秒；本轮没有展示目标难度。** 题目要求在完整 SymPy 起始库中实现词法局部绑定，并贯通替换、矩阵、导数、序列化、CSE 与数值编译。参考工程验收、最终模型提交评分和审阅分别留档，成功结果完整保留。

- [v12 题面、完整候选下载与验证边界](v12/README.md)
- [实验状态](v12/STATUS.json) · [英文样本卡](v12/SAMPLE_CARD_EN.md) · [压缩包校验](v12/downloads/SHA256SUMS.txt)

前一次 SymPy 启动仅恢复到启动记录，没有最终提交，单独保留且不计作模型失败。

## 已完成：ContactFlux v11 接触与移动网格

**ContactFlux v11 的一次最终本地提交通过 13 批语义检查、两份完整性能输入及提交范围检查，独立文件审阅未发现违规。** 任务组合共享节点网格、物理交叠传递、非线性接触、时间历史与右侧二阶路径响应。

- [v11 题面、完整候选下载与验证边界](v11/README.md)
- [实验状态](v11/STATUS.json) · [英文样本卡](v11/SAMPLE_CARD_EN.md) · [压缩包校验](v11/downloads/SHA256SUMS.txt)

候选两份完整输入分别用时 **1.532132 和 1.781974 CPU 秒**，峰值 RSS 分别为 88,932 和 98,100 KiB。26 个提交文件、120 份原始 worker 文件及运行前后完整性已核对。工程参考预检与本次最终模型评分分别留档，成功结果完整保留；正式 Brix pass@3、部署/预算等价性和客户签收仍未验证。

## 上一轮：PatchFlux-T v10 瞬态工程任务

**PatchFlux-T v10 的一次全新最终提交通过全部 24 项数值与资源检查、提交范围检查和独立代码审阅。三个完整输入用时约 0.88–3.35 CPU 秒；该成功结果保留，未证明达到目标模型难度。**

- [v10 题面、候选下载与工程证据边界](v10/README.md)
- [机器可读状态](v10/STATUS.json) · [英文样本卡](v10/SAMPLE_CARDS_EN.md) · [压缩包校验](v10/downloads/SHA256SUMS.txt)

冻结前的完整数值预检使用较早的执行包装层，后续五项修复与针对性验证保留了清晰记录。本次模型评分另在已冻结的最终包装层下重新运行了全部 24 组参考对照；21 个提交文件和 192 份原始评分文件均经哈希核对。

公开更新仅包含候选输入及状态摘要；完整参考解、评分器、原始提交与审阅证据由单独私有评审包提供。正式模型部署、token 预算等价性及强制隔离仍未验证，正式 Brix pass@3 保持 null。

## 上一轮：v9 两条独立路线

**PatchFlux-N v9.1 与 StrataGame v9 各一次全新最终提交均通过完整评分与代码审阅。StrataGame 35 组检查全部通过，最大 24 位实例用时 62.916 CPU 秒。所有成功结果保留；两题均未证明达到目标难度。**

- [v9 题面、下载与实际状态](v9/README.md)
- [机器可读状态](v9/STATUS.json) · [英文样本卡](v9/SAMPLE_CARDS_EN.md) · [压缩包校验](v9/downloads/SHA256SUMS.txt)

本次公开更新只提供候选输入及汇总状态。完整参考解、私有评分器、原始模型提交与审阅证据由单独的私有评审包提供。独立求解只使用相应 Candidate 导出；下方旧版历史含答案。

原 v9 一次启动在私有评分前因验收合同缺漏被中断，保留为无效设置，不计模型失败。v8/v8.1 的额外对称性验收条件勘误与历史结果保持不变。实际模型部署、token 用量、正式预算及强制隔离均未验证，正式 Brix pass@3 仍为 null。

## 上一轮：v8 三条路线与评测记录

**三道不同任务各完成一次独立筛查，自动通过 3/3。所有结果保留，继续开发下一轮；没有任务被宣称达到 Brix 的正式难度门槛。**

- [v8 任务、实际结果与下载](v8/README.md)
- [机器可读状态](v8/STATUS.json) · [英文样本说明](v8/SAMPLE_CARD_EN.md) · [压缩包校验](v8/downloads/SHA256SUMS.txt)

另附 PatchFlux v8.1 评测修订包，修复独立审计发现的两处边界问题，未改写原 v8 试跑结果。给求解模型只提供对应 Candidate 导出；旧版历史含答案。

## 前一轮筛选：v7 三条独立路线

**v7 的 DeltaLedger、SpanWeave、AsterScope 各完成一次全新模型筛选，均通过独立自动评分。已保留全部结果，继续开发更有挑战的版本；当前没有任务被宣称达到 Brix 的目标难度。**

- [v7 完整说明与候选包下载](v7/README.md)
- [实际筛选状态](v7/STATUS.json) · [英文样本卡](v7/SAMPLE_CARD_EN.md) · [压缩包校验](v7/downloads/SHA256SUMS.txt)

三道不同任务各跑一次，不是同一道题的三轮 pass@3。客户指定模型、8 小时 token 预算和正式隔离条件仍需按实际配置核对。新版参考解及原始模型提交保留在单独的评审包中。

## 上一轮：DeltaLedger v6

已根据实际试跑反馈，将样本改为包含递归图关系、增量查询、原子事务、精确重试及恢复的原创工程任务。**参考实现通过 45 项测试和 7 组资源检查；目标模型难度仍需按真实部署与预算校准。**

- [v6 使用说明](v6/README.md) · [完整题面](v6/candidate/TASK.md) · [英文样本卡](v6/SAMPLE_CARD_EN.md)
- [候选 ZIP](v6/downloads/Brix_Candidate_v6.zip) · [候选 tar.gz](v6/downloads/Brix_Candidate_v6.tar.gz) · [SHA-256](v6/downloads/SHA256SUMS.txt)
- [实际状态](v6/STATUS.json) · [版本变化](v6/CHANGELOG.md)

新版公开内容仅包含求解输入和汇总状态。完整参考解、评分器、原始模型提交与历史记录在单独的私有评审包中。给模型试跑时只解压 Candidate 包；本仓库下方保留的 v4 历史包含答案，不应作为整个求解工作区。

v5 和随后 v6 各三轮探索提交均全部自动通过，已如实保留并分批记录。**当前版本尚不能作为达到目标难度门槛的样本。** 工程验证与客户最终接受仍是不同状态。

## 历史版本：anytree v4（归档）

以下是原始 v4 交付导航与当时的工程结果。后续实际模型反馈认为该题偏容易；保留旧文件与记录，不再将其作为满足当前难度要求的样本。

本仓库集中保存 **v4 代码任务样本的全部交付文件、完整评审源码、测试与来源证据**。

工单：`brix-anytree-streaming-001` · 契约/评分协议：`4.0` · 参考补丁：`v2` · 交付日期：2026-12-03

**当前状态：** 技术样本与评审流程已实际复核；Alex 的 E1–E4 人工终审及目标模型难度校准待完成。此项目参考公开 FrontierCode 方法，由本项目独立编写。

## 先看交付文件

| 文件 | 用途 |
|---|---|
| [Brix_Delivery_v4.zip](deliverables/Brix_Delivery_v4.zip) | 下载整套交付，包括下面所有文件和校验摘要 |
| [Brix_Overview_v4.pdf](deliverables/Brix_Overview_v4.pdf) | 两页中文说明：任务、关键结果及验收路径 |
| [Brix_Sample_EN_v4.pdf](deliverables/Brix_Sample_EN_v4.pdf) | 一页英文样本卡，便于转交技术评审 |
| [Brix_Review_v4.zip](deliverables/Brix_Review_v4.zip) | 完整评审包，含参考解、评分器与原始结果 |
| [Brix_Candidate_v4.zip](deliverables/Brix_Candidate_v4.zip) | 求解者输入：40 个文件，含题面、源码和公开测试 |
| [Brix_Message_v4.txt](deliverables/Brix_Message_v4.txt) | 发给 Katherine 和 Alex 的群消息草稿 |
| [Brix_Verification_v4.json](deliverables/Brix_Verification_v4.json) | 最终 ZIP 解压复核的完整记录、依赖信息及文件摘要 |

## 浏览源码与证据

`kit/` 与最终 Review ZIP 的解压内容逐文件一致，内部 431 项 manifest 保持不变。

| 入口 | 内容 |
|---|---|
| [完整使用说明](kit/README.md) / [中文说明](kit/README_zh.md) | 运行、依赖、版本及证据索引 |
| [公开题面](kit/candidate/TASK.md) | 深层遍历、搜索、渲染和一次性子节点流的行为契约 |
| [参考补丁](kit/reference/patch_v2.diff) | 经过复核的实际修复和回归测试 |
| [验收标准](kit/reviewer/rubric_v4.md) | B1–B9 自动门槛与 E1–E4 人工判断 |
| [一键复核](kit/review.py) | 重放校准案例、评分器协议、来源与补充检查 |
| [当前证据](kit/evidence/current/) | 封包前实测记录；最终包检查另见交付 JSON |
| [独立审计](kit/evidence/audits/) | 参考解、评分器和官方来源核对 |
| [人工审阅记录](kit/docs/current/REVIEW_DECISIONS_CN.md) | AI 辅助初审依据；人工签收仍待完成 |
| [变更记录](kit/CHANGELOG_v4.md) / [历史材料](kit/history/) | 保留旧契约及历史结果，不改写旧试跑 |
| [正式模型试跑协议](kit/MODEL_RUN_PROTOCOL.md) | 目标模型、预算、隔离、轨迹及判分的准备要求 |

## 本地运行

在仓库根目录，使用 Python 3.12 和 Git：

```bash
python3 -B kit/review.py --output-dir ./review_results
```

输出目录必须不存在或为空。默认检查使用标准库，不联网、不自动安装依赖。

若要重现完整上游回归，系统还需有 Graphviz 的 `dot` 命令（实测 2.42.4），并安装固定 Python 测试依赖：

```bash
dot -V
python3 -m venv .venv
.venv/bin/python -m pip install -r kit/upstream_audit/test-requirements.txt
.venv/bin/python -B kit/review.py --full-upstream --output-dir ./review_results_full
```

首次依赖安装可能联网。缺少 Graphviz 时，上游会跳过一项图像生成测试，不能复现记录中的完整 163/163。

## 已测结果

- 参考解 B1–B9 全通过，提交测试 9/9。
- 8 个历史校准案例加历史 C，9/9 分类符合预期；应失败的案例确实失败。
- 评分器协议对照 22/22；参考解和历史替代解 B 各通过 15 项补充检查。
- 原版、参考解与历史 C 分别通过 163 项 pytest、720 条源码 doctest、160 条文档 doctest，分别计数。
- 在 128 兄弟节点的惰性流上，参考解返回首个子行前读取 2 项，历史 C 读取 128 项。C 即使通过自带的 19 项测试，仍不满足 B7。
- 33 个运行时源码文件及 LICENSE、METADATA，共 35/35 与官方 anytree 2.13.0 wheel 一致；37 个 RECORD 哈希匹配。
- 最终 Review ZIP 解压后完整复跑，执行前后 431/431 个 manifest 条目匹配。

完整逐项记录见 [最终验证 JSON](deliverables/Brix_Verification_v4.json)。这些是样本及评审器的验证结果，不是目标模型通过率。

## 使用范围与出处

仓库含参考答案和私有评分材料。安排独立求解时仅提供 Candidate 包，评审材料由评审者保管。本地评审器用于可信随包样例，进程分离不构成恶意代码沙箱；正式外部代码/模型试跑需要另行验证的隔离环境。

上游 Apache-2.0 [许可证](kit/candidate/LICENSE) 和 [来源说明](kit/candidate/PROVENANCE.md) 已保留。原创 pilot 的商业条款另行约定。本仓库不代表官方 FrontierCode 结果、上游维护者签收或 Brix/Google 接收决定。

历史日志中的工作区绝对路径是原始执行记录；当前入口按自身文件位置解析路径，可在其他目录运行。GitHub 根目录仅增加导航及忽略规则，冻结评审材料保持原样。

