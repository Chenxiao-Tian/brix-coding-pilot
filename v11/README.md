# ContactFlux v11：移动网格、接触切换与历史响应

**工程验收已完成，题目已冻结；一次全新上下文独立求解已开始，结果尚未评分。**
正式 Brix `pass@3`、服务端模型身份、token 用量及客户签收状态均未得到验证。
本目录包含可交给独立求解者的起始代码、完整题面、公开样例和固定性能输入。

## 任务要求

实现 `contactflux.solve(problem)`：在连续共享节点的三角网格上计算多步非线性接触状态，
并返回沿指定右侧抛物线路径的一阶、二阶状态变化和目标函数变化。
各时刻网格独立运动，旧网格上的物理场通过交叠积分进入当前状态；接触可在一阶或二阶打开。
返回的是唯一状态，题目不要求选择一组非唯一接触乘子。

这是有限规模、明确输入域下的工程实现任务。所有正确的通用算法均可使用，
包括数值微分；没有指定必须遵循某种求解器形状。

## 下载与运行

| 文件 | 内容 |
|---|---|
| [Brix_Candidate_ContactFlux_v11.zip](downloads/Brix_Candidate_ContactFlux_v11.zip) | 完整 12 文件候选包 |
| [Brix_Candidate_ContactFlux_v11.tar.gz](downloads/Brix_Candidate_ContactFlux_v11.tar.gz) | 内容相同的 tar.gz |
| [SHA256SUMS.txt](downloads/SHA256SUMS.txt) · [ARCHIVES.json](downloads/ARCHIVES.json) | 压缩包哈希与逐文件解压核验 |
| [TASK.md](task_docs/TASK.md) | 数学、API、精度与资源合同 |
| [SAMPLE_CARD_EN.md](SAMPLE_CARD_EN.md) · [STATUS.json](STATUS.json) | 英文样本卡与状态快照 |

```bash
python -m zipfile -e Brix_Candidate_ContactFlux_v11.zip clean-contactflux
cd clean-contactflux/Brix_Candidate_ContactFlux_v11
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -m unittest public_tests.py
```

起始 `solve` 故意尚未实现，需要先完成实现。只修改 `contactflux/`，自写测试放在
`submission_tests/`。题面、公开测试、依赖与固定输入保持不变。

## 已完成的验证

最终参考实现已在最终评分包装中完成 **13 批语义检查和两份完整性能输入**。
输入在当前调用返回后及整批后均不变；导入路径来自提交目录；
运行前后的参考源码与评分器文件哈希相同。

| 固定输入 | Worker CPU | Worker 峰值 RSS | 结果 |
|---|---:|---:|---|
| `full_16x12_8` | 222.813 秒 | 132,172 KiB | PASS |
| `full_16x16_8` | 300.991 秒 | 158,160 KiB | PASS |

每份完整输入的合同上限为 1800 CPU 秒、4096 MiB RSS，另有 8192 MiB 地址空间保护。
CPU 统计包含导入、输入处理、求解、输出验证及序列化；这些运行上限与编程预算是不同概念。

16×12 与 16×16 网格分别包含 413、545 个节点，均计算八步。
精确二阶状态误差证书复现的最大分量上界分别为
`1.4374508520836984e-11` 与 `1.1992347003010234e-11`。
证书包含从修复中心到实际返回数值的距离；它复用作者的有理数几何代码，
另有独立几何/实参数诊断，不能把两者合称为完全独立的严格区间复核。

16 种实际错误算法均被公开分量容差拒绝；17 项包装、导入、输入保护、资源归因和输出传输控制通过。
控制运行后仅澄清了候选 README 对公开样例答案的访问说明，五个执行代码文件保持相同；具体哈希关系见 `STATUS.json`。
这些是验收工具检查与作者工程证据，不是模型失败次数。
候选数值验收只使用题面给出的分量容差，没有附加隐藏的残差或对称性要求。

## 冻结与模型评测

冻结清单 SHA-256：`8a3a55134dcda9cb170f53b9cf0b01d13910efb32f1a00a2125eacd36f26b994`。

本轮 `contactflux_screen_01` 已向全新上下文提供冻结候选导出，题面、参考与评分器保持不变，并在最终提交后统一评分。
本地请求配置为 `gpt-6.2-astra / max`；这不是服务端实际型号或 Brix 配置等价性的证明。
若后续需要三轮确认，先前选定的八小时表示每轮编程墙钟上限，不换算成未观测的 token 预算。

公开目录没有参考答案、私有评分器或隐藏期望。完整私有审阅包另行交给评审者。
共享工作区中的读取指令不构成强制隔离；正式跑分需要独立的受控执行环境。
仓库旧版本含答案，独立求解者应只使用本版本候选导出。
