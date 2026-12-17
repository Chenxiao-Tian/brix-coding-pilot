[下载完整 Oracle ZIP](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/tessera14-v7/oracle/Tessera14_v7_Oracle.zip) · [算法证明](SOLUTION.md) · [完整答案](answer.txt) · [求解源码](reference/solve.cpp)

完整包 SHA-256 `4f6b58bc6990e541ba63d2892eccb8a65cc12cf02ba9f8ee99d0b62118786466`

# Tessera 14 v7 · 参考解与复核

**评审专用，含完整答案。** 独立测评只分发单独的 Blind ZIP。公开题面和判题器放在 [public](public/README.md)，推导见 [SOLUTION.md](SOLUTION.md)。

## 在空目录复现

解压完整的 Oracle 压缩包后，在其根目录运行以下命令。Linux、GCC 11 或更新版本和标准 C++17 库即可。若只使用仓库的网页预览，请先下载压缩包，里面包含完整数据和答案。

```bash
sha256sum -c SHA256SUMS
sh run.sh work
cmp answer.txt work/answer.txt
sh audit.sh work/answer.txt
```

第一条命令校验包内文件。第二条命令编译参考程序与公开判题器，在 `work` 下重建解并打分。第三条命令比较本次产物与已保存的参考解，最后一条命令逐对复查矩阵秩。判题只检查数学条件，接受与参考解不同的正确答案。

| 验证对象 | 通过时的值 |
|---|---:|
| 平面约束 | 16,383 / 16,383 |
| 构成置换的非零输入方向 | 16,383 / 16,383 |
| 矩阵差满秩的无序消息对，含消息 0 | 134,209,536 / 134,209,536 |
| 公开判题器得分 | 1 |

## 明确区分求解和出题

- [solve.cpp](reference/solve.cpp)、[split.hpp](reference/split.hpp) 和 [labels.hpp](reference/labels.hpp) 只需要公开输入。先利用未出现的点识别三元轨道，再由二元和三元方程推导出三组映射空间。每条消息至多检验 9 个候选。
- [generate.py](reference/generate.py) 用于重建公开实例。[verify_fixture.py](qa/verify_fixture.py) 独立地用多项式运算检验出题构造与参考解一致。两者都不参与盲测判定或参考程序的实际求解。
- [公开判题器](public/check.cpp) 遍历非零输入方向。[独立复核程序](qa/audit.cpp) 同时对 64 对矩阵做二元消元，两者使用不同的输入解析、平面匹配和全局检验实现。
- [运行记录](qa/replay.json) 来自只复制求解源码、公开输入、判题器和运行脚本的临时目录。机器负载会影响耗时。

## 可选复核

额外测试使用 Python 3.12 标准库。保持断言开启。生成其他随机实例并求解需要数分钟。

```bash
g++ -O3 -std=c++17 qa/audit.cpp -o work/audit
python3 qa/selftest.py work/audit work/check
python3 qa/verify_fixture.py
python3 qa/replay.py .
python3 qa/variants.py
```

[判题器对照](qa/controls.txt) 含 19 个提交样本和 2 个无效输入检查。所有合法输入上的裁决均一致。另见 [随机实例记录](qa/variants.jsonl)。参考解针对本题的结构设计。对其他任意手工构造的实例没有通用求解保证。
