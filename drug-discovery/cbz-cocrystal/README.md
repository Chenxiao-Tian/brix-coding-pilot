# 卡马西平共晶悬液能否多取一份复测样？

**药物发现 · 工艺与制剂 01**　|　中文题面　|　离线作答　|　公开样题

[下载盲测包 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/drug-discovery/cbz-cocrystal/CBZ_Blind.zip) · [复制整题 TXT](CBZ_Blind.txt) · [浏览题面](blind/题面.md) · [输入数据](blind/数据/)

一杯悬液已经取过两次样，分析组还想留 5.00 mL 做复测。取走的澄清液可以用等体积缓冲液补回，但杯中晶体还能满足试验标准吗？这道题要求在三种卡马西平共晶中作出选择，给出可执行的加料范围，并复盘一个偏差批次。

## 独立试答

把 [盲测包](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/drug-discovery/cbz-cocrystal/CBZ_Blind.zip) 解压到空目录，或直接把 [纯文本题目](CBZ_Blind.txt) 粘贴到新会话。两种方式使用相同的三份材料。

| 文件 | 内容 |
|---|---|
| [题面.md](blind/题面.md) | 任务与 `result.json` 交付格式 |
| [eutectic.csv](blind/数据/eutectic.csv) | 三种共晶的双固相平衡读数 |
| [study.md](blind/数据/study.md) | 试验条件、设备限制与放行标准 |

本仓库公开了参考答案。做独立测试时只提供盲测材料，并关闭网页检索和对本仓库的访问。公开样题可用于复现与教学，无法保证对联网模型保密。

## 答后核对

| 评审材料 | 用途 |
|---|---|
| [参考结果 JSON](review/result.json) | 逐项核对处方区间、放行决策、体积上限和九行相态记录 |
| [标准答案与容差](review/答案.md) | 查阅平衡条件、库存变化、边界证明和评分建议 |
| [数据出处与试答记录](review/出处.md) | 核查原表、单位换算、AI 辅助情况及测试范围 |
| [完整审阅稿 ZIP](https://github.com/Chenxiao-Tian/brix-coding-pilot/raw/refs/heads/main/drug-discovery/cbz-cocrystal/CBZ_Review.zip) | 保留 2026-12-20 原稿的一题一文件夹结构，含答案 |

三次独立 Codex 试答的计算结果与参考值一致，未取得三份严格符合格式的 JSON 答卷。千问主力模型试答及专家手写审核尚未完成。这里不报告模型通过率。

## 资料来源与许可

实验读数来自 Surov 等发表于 *Pharmaceutics* 的[论文表 3](https://doi.org/10.3390/pharmaceutics15030836)。数据按原表转换为 mM。取样安排、设备档位、偏差批和验收标准均为本题设定。参考答案仅解释这套体外模型下的结果。

本题以 [CC BY 4.0](LICENSE.md) 发布，许可范围限于本目录。引用实测数据时请同时注明原论文及数据改动。
