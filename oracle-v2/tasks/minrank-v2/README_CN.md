# MinRank v2：可从公开输入计算的参考解

## 版本与范围

任务编号为 `brix-structured-affine-minrank-128-v2.0`。这是一道重新构造、明确增加结构条件的新题。它保留了 128×128 矩阵、512 个二元系数、GF(2) 运算和秩不超过 64 的目标。**它不是原始随机 MinRank v1 的补解。v1 的三次模型失败记录不适用于这个新实例。**

原始 v1 的私有包保存了构造时的有效见证，但未包含从公开矩阵恢复该见证的算法。本版本不把那个见证包装成求解器；它的参考程序只读取新题的公开 `instance.json`。

## 新增的公开结构保证

设 V=GF(2)^128。系数矩阵 M1,…,M512 的列空间之和 W 恰好是 64 维。常数矩阵 M0 诱导的商映射 V→V/W 也具有秩 64。题目明示这两个条件与有解保证；没有隐藏的额外假设。

原始 v1 的系数矩阵没有这些共同像空间条件。增加结构使参考求解可以化为精确线性代数，也可能显著降低模型难度。因此必须重新开展独立模型测评，不能承诺它仍满足“三次均失败”。

## 参考算法为什么正确

从公开系数矩阵的列中恢复 W 的基。求一个满行秩矩阵 Q，使 ker(Q)=W。由于 QMi=0（i≥1），对于任何系数 x，A(x)=M0+ΣxiMi 都满足 QA(x)=QM0。

令 K=ker(QM0)。由公开保证，rank(QM0)=64，因此 dim(K)=64。

**必要性。**若 rank(A(x))≤64，则 ker(A(x))⊆K，而 dim ker(A(x))≥64。两个空间只能相等，因此 A(x) 在 K 上为零。

**充分性。**若 A(x) 在 K 上为零，则 K⊆ker(A(x))，从而 rank(A(x))≤128−dim(K)=64。

因此原秩条件等价于 A(x)k=0 对 K 的每个基向量 k 成立。这是一组关于 512 个未知系数的 GF(2) 线性方程。参考程序精确求解该系统，写出答案，并重新计算所得矩阵的秩。

本实例的生成过程先选择互补的注入 L,Z，以及满行秩的 F，再取 Mi=LDi 和 M0=ZF+ΣciMi。存在性由 c 保证，但 c 不被保存。生成器不参与参考求解。发布的固定输入与其 SHA-256 是复现依据。

## 文件与输入输出

- `public/instance.json`：新题的全部矩阵和公开结构声明。
- `instruction.md`：面向被测 agent 的题目，约定容器路径 `/app/data/instance.json` 与 `/app/answer.json`。
- `solution/solve.py`：标准库参考求解程序，只读取 `--instance` 指定的公开文件。
- `authoring/generate.py`：作者侧生成器，使用系统随机数，不保存种子或构造答案。
- `authoring/independent_check.py`：独立验收程序，不导入参考解，采用显式 0/1 数组进行 GF(2) 消元。
- `evidence/`：本地实际运行和正负例核验记录。它们不等于 Harbor 容器 Oracle 运行记录。

公开数据中 `matrices[i]` 对应 Mi，矩阵按行存储，每行是 32 位十六进制字符串，整数位 j 对应列 j。答案是 `{"x_bits":"..."}`，其字符 i 对应 M(i+1) 的系数。其余元数据不包含答案、随机种子或子空间基。

## 本地复现

从本目录运行：

```bash
python3 solution/solve.py --instance public/instance.json --output evidence/answer.json --report evidence/solver_report.json
python3 authoring/independent_check.py --instance public/instance.json --answer evidence/answer.json
```

参考解、验收器均只需 Python 标准库，无外部依赖、网络请求或私有见证读取。实际环境、用时、哈希、正例与负例结果见 `evidence/local_validation.json`。主交付已另外配置 Harbor 环境和测试入口并完成容器验证，见[上层 Harbor 原始记录](../../validation/harbor-run-47966304995/README.md)。
