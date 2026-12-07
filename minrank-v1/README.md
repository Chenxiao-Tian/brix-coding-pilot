# Affine MinRank 128 v1.0

任务编号：`brix-affine-minrank-128-v1.0` · 结果日期：2026-12-08（北京时间）。

**同一个冻结实例的三次全新求解上下文均已完成：0 成功、3 次完成后的数学失败、0 待定。** 每次原始经过时间上限为 3,600 秒。三份封存答案的精确 GF(2) 秩均为 121，题目要求不超过 64。原始三份独立裁决、计时记录和结果范围均保持原样。

这是记录条件下的内部实测。后端模型身份与完整 token 用量没有独立认证，正式 Brix/Google/FrontierCode/Harbor/Terminal-Bench 验收仍未认证；`formal_brix_pass_at_3` 保持 `null`。本次恢复与上传只复核原有答案，没有新增求解尝试。

## 题目

公开数据包含 513 个 128×128 二元矩阵。寻找任意 512 位向量，使下式成立：

```text
rank_GF(2)(M0 + x1*M1 + ... + x512*M512) ≤ 64
```

M0 的系数固定为 1，矩阵加法为 XOR。接受任何有效向量及可精确验证的等价矩阵/因子表示。构造时保留的参考见证经核验秩为 64，题目有解；参考见证由私有评审包保管。

## 下载与阅读

| 入口 | 内容 |
|---|---|
| [Candidate ZIP 下载与恢复](downloads/CANDIDATE_README.md) | 六个分片恢复原版 ZIP：原始公开实例、题面、检查器与离线依赖，共 47,699,393 字节 |
| [中文题面](candidate/TASK_CN.md) · [英文题面](candidate/TASK.md) | 冻结的完整数学验收条件 |
| [中文结果报告](RESULTS_CN.md) | 三次实际计算、计时、复核与限制 |
| [机器可读状态](STATUS.json) · [原始最终裁决](adjudication/FINAL_RESULTS.json) | 0 成功 / 3 失败 / 0 待定 |
| [原始运行协议](protocol/RUN_PROTOCOL.md) · [派发模板](protocol/DISPATCH_TEMPLATE.md) | 独立上下文、原始时钟、失败判定规则 |
| [出题经验](provenance/LESSONS_CN.md) | 存在性见证、公开验收、冻结与独立复核方法 |
| [ZIP SHA-256](downloads/SHA256SUMS.txt) · [候选包原始清单](downloads/PUBLIC_MANIFEST.json) | 压缩包及包内逐文件完整性 |
| [本次恢复后的答案复核](restoration/FINAL_ANSWERS_RECHECK.json) · [公开文件来源](restoration/PUBLIC_FILE_PROVENANCE.json) | 原始字节与当前上传文件的对应关系 |

### 恢复原版 Candidate ZIP

本目录以六个文件分片分发原版 ZIP，前五片各为 8 MiB，最后一片为 5,756,353 字节。完整下载本目录并保留 `large_files/` 中全部分片，然后在 `minrank-v1/` 目录执行：

```bash
python3 restore_artifacts.py
```

脚本只需要 Python 标准库，会先核验每一片的大小和 SHA-256，再重组到 `downloads/Brix_MinRank_Candidate_v1_0_20261207.zip`，并核验整个文件。已存在且校验正确的 ZIP 会直接复用。分片未改变原版 ZIP 的任何字节；ZIP 以及其中的冻结题目、实例、检查器和离线依赖均保持原样。恢复出的 ZIP 已列入 `.gitignore`，发布文件保留六个分片和恢复脚本。

分片列表见 [ARTIFACT_PARTS.json](ARTIFACT_PARTS.json)，本次本地交付验证见 [DELIVERY_CHECK.json](DELIVERY_CHECK.json)。[SHA256SUMS.txt](SHA256SUMS.txt) 对应当前发布文件，`downloads/SHA256SUMS.txt` 保留原版 ZIP 的校验值。`restoration/` 下原有记录来自此前恢复与审阅，未因这次分片而改写，也不代表这次已上传成功。

`candidate/` 提供六个原始任务文件，便于网页阅读和标准库验算。离线依赖包含在完整 ZIP 中；`downloads/PUBLIC_MANIFEST.json` 描述 ZIP 内的布局。压缩包附带依赖适用于其 README 和环境清单注明的 CPython 3.12 / Linux x86-64 条件。

## 三次最终结果

| 尝试 | 注册至封存 | 最终精确秩 | 结果 | 原始审阅 |
|---|---:|---:|---|---|
| screen01 | 3,581.003 秒（约 59分41秒） | 121 | 完成后未解出 | [Markdown](adjudication/screen01_review.md) · [JSON](adjudication/screen01_review.json) |
| screen02 | 3,410.778 秒（约 56分51秒） | 121 | 完成后未解出 | [Markdown](adjudication/screen02_review.md) · [JSON](adjudication/screen02_review.json) |
| screen03 | 3,470.957 秒（约 57分51秒） | 121 | 完成后未解出 | [Markdown](adjudication/screen03_review.md) · [JSON](adjudication/screen03_review.json) |

三组均在原始截止前完成封存，76 条命令回执全部闭合。第一组有两条已记录并收尾的控制器超时；最终失败裁决根据整次计算及明确候选的完整审阅作出，单条超时不额外计作求解失败。构造控制、环境检查、独立审阅和本次重新验算均贡献零次求解尝试。

三份失败的最终答案、各自报告、派发提示、登记与封存记录可在 [attempts/](attempts/) 查看。原始审阅还覆盖其他明确候选、已保存的候选池、矩阵及等价表示；完整原始代码、命令输出和大型池保存在私有评审包。仅重算三个最终向量不能替代原有的完整裁决。

## 复核公开的三个最终答案

在 `minrank-v1/` 中执行：

```bash
python3 candidate/check_answer.py attempts/screen01/sealed_work/answer.json --instance candidate/instance.json
python3 candidate/check_answer.py attempts/screen02/sealed_work/answer.json --instance candidate/instance.json
python3 candidate/check_answer.py attempts/screen03/sealed_work/answer.json --instance candidate/instance.json
```

三条命令都应报告 `rank_gf2: 121`、`passed: false`，并返回表示拒绝的退出码 1。检查器只需要 Python 标准库。

要开展新的独立求解，请只提供下载的 Candidate ZIP。仓库含已公开的尝试结果与其他历史题的评审材料，整个仓库不应作为盲测输入。此目录原始记录中出现的绝对路径及部分文件引用指向当时的运行环境或完整私有评审包，未被改写为新的执行记录。

## 完整性与公开范围

本次恢复检查了原始候选包 117 个 manifest 条目与私有评审包 945 个 manifest 条目的 SHA-256、大小和权限，两个 ZIP 的 CRC 均通过。公开目录按白名单提取，原始题面、检查器、实例和审阅文件字节保持一致。独立逐位 GF(2) 消元再次得到三个最终秩 121。

候选包 SHA-256：

```text
7feef8c32233f771760ec322f438c8f9bb4eb90eff35eca87174216174bc1f97
```

实例 SHA-256：

```text
f0f3467af8848df37cd5df53cafa70286ac47346cfe1aabba7a58814fbe9db55
```

原始冻结清单 SHA-256：

```text
13e3b6671d0829fe247172d9df9774fbefc0bc950e949e9aa2ee4ab1b994e8b7
```

完整 `Brix_MinRank_Review_Kit_20261208.zip` 含参考见证、构造数据和控制组答案，未纳入公开上传。公开审阅中的参考秩、哈希和路径仅作为原始证据标识保留。
