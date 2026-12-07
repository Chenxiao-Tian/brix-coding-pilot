# 公开图中的 32 顶点团：三次独立尝试均未解出

任务编号：`brix-explicit-graph-clique32-v1.0` · 更新：2026-12-08

**同一冻结实例、三个全新求解上下文，完成 0 次成功、3 次失败、0 次待定。三份独立复核均已完成。** 本结果针对原始记录环境和预算，正式客户运行器认证及客户验收尚未完成。

## 题目

给定 16,384 个顶点的完整公开无向简单图，明确找出至少 32 个互不相同的顶点，使它们两两相连。32 个顶点需要满足全部 496 条成对边关系。任何合格团都接受，不要求与保留的参考集合相同。

图文件为 33,554,432 字节，包含 67,106,584 条无向边。该题与此前整数分解、固定个数子集和及已核查的其他候选具有不同的主要计算对象和验收关系。

## 题面、下载与结果

| 内容 | 入口 |
|---|---|
| 中文题面与冻结英文题面 | [TASK_CN.md](TASK_CN.md) · [public/TASK.md](public/TASK.md) |
| 完整公开图与元数据 | [图数据分片与校验](ARTIFACT_PARTS.json) · [instance.json](public/instance.json) |
| 精确检查器与读取器 | [check_answer.py](public/check_answer.py) · [graph.py](public/graph.py) |
| 新的独立求解所用 Candidate ZIP | [候选包分片](large_files/) · [恢复脚本](restore_artifacts.py) · [原 ZIP SHA-256](downloads/SHA256SUMS.txt) |
| 中文结果报告 | [RESULTS_CN.md](RESULTS_CN.md) |
| 机器可读状态和最终裁决 | [STATUS.json](STATUS.json) · [FINAL_ADJUDICATION.json](FINAL_ADJUDICATION.json) |
| 三份独立审查 | [第一次](evidence/reviews/screen01_review.md) · [第二次](evidence/reviews/screen02_review.md) · [第三次](evidence/reviews/screen03_review.md) |
| 原始求解文件与命令记录 | [attempts/](attempts/) |
| 出题经验与质量标准 | [LESSONS_CN.md](LESSONS_CN.md) · [QC_RUBRIC.md](QC_RUBRIC.md) |
| 公开范围、来源及文件完整性 | [PUBLICATION_MANIFEST.json](PUBLICATION_MANIFEST.json) · [FREEZE.json](FREEZE.json) |

## 三次实际结果

每次原始经过时间预算为 3,600 秒，包含规划、执行和工具等待。模型和推理设置继承当前部署，没有显式覆盖；服务端实际身份未独立认证。每次命令分配两个不同逻辑 CPU，宿主机和内存共享。

| 尝试 | 最好已验证团 | 该集合全部边检查 | 最后已记录命令相对起始时间 | 独立裁决 |
|---|---:|---:|---|---|
| screen01 | 20 顶点 | 190 / 190 | 59 分 41.355 秒 | 失败：不足 32 顶点 |
| screen02 | 21 顶点 | 210 / 210 | 59 分 15.016 秒 | 失败：不足 32 顶点 |
| screen03 | 21 顶点 | 210 / 210 | 59 分 44.234 秒 | 失败：不足 32 顶点 |

61 条命令回执均闭合；它们是三次尝试内部的命令，不是 61 次独立尝试。第一轮收尾文字报告刷新出错，旧 `REPORT.md` 和空 `run_summary.txt` 原样保留；答案、精确检查结果和结构化结果已先保存，最终判定由独立复核支持。原始记录问题的完整说明见中文结果报告。

## 下载和恢复完整图与候选包

两个大文件按 8 MiB 分片存放在 `large_files/`；[ARTIFACT_PARTS.json](ARTIFACT_PARTS.json) 记录每片及原文件的大小与 SHA-256。

克隆仓库后，在本目录运行：

```bash
python3 restore_artifacts.py
```

脚本仅使用 Python 标准库，不联网；逐片验证后恢复 `public/graph.bin` 和 `downloads/Brix_Clique32_Candidate_v1_0_20261207.zip`，并再次核对原文件哈希。发布前已实际重组并与原交付逐字节比较，两者完全一致。新盲测使用恢复得到的 Candidate ZIP。

## 在本目录检查实际提交

标准 Python 3.12 即可读取图并检查边：

```bash
python3 public/check_answer.py attempts/screen01/work/answer.json
python3 public/check_answer.py attempts/screen02/work/answer.json
python3 public/check_answer.py attempts/screen03/work/answer.json
```

三条命令均应确认相应集合的全部边，再以顶点数不足返回未通过。检查器的非零退出码在此是预期结果。新的答案可用相同检查器核验；运行原始命令控制器需要记录的 Linux 工具链与路径适配，详见 [PACKAGE_README.md](PACKAGE_README.md)。

## 公开与复核范围

本目录沿用仓库现有的候选与含答案评审材料分开发放方式。完整公开输入、原始尝试、三个审查报告及其辅助记录已发布。构造见证、参考证书和含答案的完整 Review ZIP 继续单独交付评审者；本目录不含 `private/`。

`RESULTS_CN.md`、最终裁决及复制的证据保持原始字节。它们引用的 `private/` 路径和参考见证检查命令属于另行交付的完整复核包，不是本公开目录内的文件。`LESSONS_CN.md` 是试跑前写定的设计经验；实际成绩以最终裁决为准。`attempts/smoke` 是控制器预检，不计入三次求解。

新的盲测求解只接收 Candidate ZIP。其余结果和历史仓库内容是评审资料。公开图的参考见证已验证全部 496 条边；保留构造见证不等于从公开输入重新求解。

三次失败仅针对这个冻结实例、记录环境和原始预算，不是普遍困难性证明，也不表示与 Ramsey 数 R(5,5) 等难。正式 Brix/Google/Harbor 客户认证未完成，`formal_customer_pass_at_3` 保持 `null`。

## 固定身份

- 图 SHA-256：`3e2d2333640584ed402b7ce055e1fa93468734a7c9714788f1835fcf686b4d66`。
- 冻结清单 SHA-256：`3e54de2dfe8ee596934e712c72fb1898b7c0a072728e5b63f41628051269f31b`。
- 最终裁决 SHA-256：`fae09cf1e3e31df0a2809d48c11258f6d628f42f82e8dc82121f68fda61172cf`。
- Candidate ZIP SHA-256：`fd96689926e71d333076612bbf0ca6c4bb1b5842dad3d8c13851580c776a91da`。
