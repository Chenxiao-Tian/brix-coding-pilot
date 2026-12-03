# SymPy Let v12：原生符号表达式集成任务

**当前状态：一次本地最终筛查已通过冻结评分器全部六阶段及独立代码审阅；没有展示出所要求的失败难度。** 本地请求配置为 `gpt-6.2-astra / max`；实际服务端部署、token 用量和 Brix 正式配置等价性未验证，正式 `pass@3` 保持 `null`。

这道题要求在完整 SymPy 1.14.0 起始源码中加入 `Let(bindings, body)`。需要同时处理顺序词法作用域、避免变量捕获的替换、标量与矩阵值、可共享的一阶和二阶导数、序列化、原生 CSE，以及 `math` / `numpy` 数值代码生成。交付物是实际库补丁。

## 获取完整候选包

| 内容 | 链接 |
|---|---|
| 完整候选 ZIP，含全部 1,581 个文件 | [Brix_Candidate_SymPy_Let_v12.zip](downloads/Brix_Candidate_SymPy_Let_v12.zip) |
| 同内容 tar.gz | [Brix_Candidate_SymPy_Let_v12.tar.gz](downloads/Brix_Candidate_SymPy_Let_v12.tar.gz) |
| 压缩包 SHA-256 与实际解压核对 | [SHA256SUMS.txt](downloads/SHA256SUMS.txt) · [ARCHIVES.json](downloads/ARCHIVES.json) |
| 题面网页预览 | [TASK.md](task_docs/TASK.md) |
| 英文样本卡 | [SAMPLE_CARD_EN.md](SAMPLE_CARD_EN.md) |
| 机器可读实验状态 | [STATUS.json](STATUS.json) |

`task_docs/` 仅供网页浏览。实际解题请解压完整候选包，里面包含完整 `project/sympy/`、许可证、发行元数据、固定基线清单和公开测试。起始源码刻意尚未实现 Let；实现后再运行下列检查。

```bash
python -m zipfile -e Brix_Candidate_SymPy_Let_v12.zip clean-sympy-let
cd clean-sympy-let/Brix_Candidate_SymPy_Let_v12
python -B public_tests.py --project project
python -B run_shared_workload.py --project project
python -B run_baseline_regressions.py --package-parent project --output submission_tests/regression_results
```

使用 Python 3.12、mpmath 和 NumPy 2.3.5。最后一个输出目录必须尚不存在。公开契约规定了生产源码修改范围，以及原生类登记测试唯一的追加例外；原有测试、资源、许可证与元数据保持受保护。

## 独立模型提交的实际结果

`sympy_let_screen_02` 已最终提交、捕获并评分。全部六阶段通过：6 项公开测试、124 项独立特征检查、10 项补充检查、32 组共享链配置及 37 个选定原生回归文件。全部 1,924 个原有回归结果逐项相同；另加两个合规测试，汇总为 1,806 PASS、96 SKIP、23 XFAIL、1 XPASS。

完整评分用时 **60.133 CPU 秒、60.350 墙钟秒**，峰值 worker RSS **156,204 KiB**，没有资源超限。独立材料审阅核对了全部 1,584 个捕获文件、16 个变化路径及 25 份原始评分记录。原有测试前缀完整保留；所有载入的 SymPy 模块来自最终提交；执行期间源码和评分器均未变。未发现答案硬编码、测试识别、私有路径读取或评分干预。

这是一次本地筛查成功。材料审阅无法独立证明历史读取行为或服务端实际模型，正式 Brix `pass@3` 仍未知。成功结果完整保留，没有因本轮成功而改动题面或追加判分门槛。

## 已完成的工程验证

参考实现已在最终冻结评分器下完整重跑六阶段并通过，用时 144.838 CPU 秒、145.051 墙钟秒，峰值 worker RSS 为 155,716 KiB。该运行包含六项公开测试、八类基础输入上的 124 项独立检查、十项补充检查、32 组共享链配置，以及 37 个选定上游测试文件。

原有结果为 1,804 PASS、96 SKIP、23 XFAIL、1 XPASS；参考实现另加两项合规的类重建测试，得到 1,806 PASS，其余结果不变。这不是整个 SymPy 测试套件的运行结果。

早前完整预检及随后七处工具／文档修正的历史记录继续保留。本轮另外对最终冻结版本完成了完整验收，并逐文件确认候选、参考和评分器仍与原冻结清单一致；执行期间源码与可信评分工具均无变化。所有已载入的 SymPy 模块来自被捕获的项目。错误实现控制与作者开发错误属于工程证据，不计作模型失败。

## 冻结与评测边界

冻结清单 SHA-256：

```text
a79893e7b830d170b360e8689635e941c0f04b3d42135544662b609626d34279
```

前一轮 `sympy_let_screen_01` 只恢复到启动记录，候选源码尚无改动，也没有最终提交；单独保留为未完成记录，不计模型失败。本轮 `sympy_let_screen_02` 从同一冻结候选开始，并已完成最终评分及审阅。初始上下文全新，没有人为短编程截止时间，也未提供私有评分反馈。用户要求继续时接续同一代理及代码，不另计独立样本。根据预先选定的政策，只有出现经复核有效失败才开启三轮确认；本轮成功，因此未启动确认批次。不同题目、版本或探索结果不合并。

共享工作区的指令边界不等于强制隔离。八小时在未来本地确认中表示每次编程的墙钟上限，不能换算成未观测的 token 预算。正式 Brix 接受与模型难度结果均不能由参考实现通过推出。

本目录公开候选输入及状态摘要。参考答案、私有评分器、原始提交和完整审阅资料单独提供。仓库旧版本含答案，独立求解只使用本版本 Candidate 导出。SymPy 的原许可证和署名信息保留在包内；本任务不代表 SymPy 上游、Brix 或 Google 的正式签收。
