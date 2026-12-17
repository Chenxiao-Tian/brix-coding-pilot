# Shuttle-217 v3 · Oracle 参考解

**评审专用，内含答案。** [下载完整复现包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/shuttle217-v3/oracle/Shuttle217_v3_Oracle.zip) · [完整答案](answer.json) · [两种解法推导](SOLUTION.md) · [容量最优性证明](OPTIMALITY.md)

两种程序都从公开的 23,436 条查询恢复两张表。每张恰好使用 3,906 个单元，全部查询均通过。它们都利用 217 位坐标的循环结构，求解时无需生成参数、预存答案或图结构证书。

## 解题思路

把每条查询视为一条边，左右端点分别是两张表中的单元。只要找到哪些查询共用端点，就可以任选一个端点赋值为零，沿边用异或推回其余表项，并检查全部边是否一致。

- [主解](solve.py) 和 [C++ 筛选程序](sieve.cpp) 在盲测前冻结。对 66 组循环投影检查三次以内多项式的求值矩阵，找出两组秩下降的投影。利用其中的线性关系恢复两侧标签。一次独立资源复核共用 9.59 秒，含编译和判题。
- [补充解法](alternative.py) 在冻结后编写，纯 Python 标准库实现。统计各组投影余式的出现次数，找出频数之和为 6 的配对，再重建端点。一次求解用时 0.57 秒，不含判题。

## 复现

先解压完整复现包。仅检查参考答案和运行补充解法需要 Python 3.10 或更新版本。主解另需 GNU C++17，独立交叉验证需要 NumPy。

```sh
unzip Shuttle217_v3_Oracle.zip -d oracle
cd oracle
python3 public/check.py reference/answer.json
python3 -I -B reference/alternative.py public/queries.json alternate.json
python3 public/check.py alternate.json
python3 -I -B reference/solve.py public/queries.json rebuilt.json
python3 public/check.py rebuilt.json
```

运行 `python3 -B verify.py` 可复核两套求解器、容量下界证书及模拟查询。运行 `python3 -B verify.py --extended` 可追加验证 19 份不同输入、34 个判题案例及 27 个证明证书案例。

每台服务器只需缓存 7,812 个数据块，相比逐条缓存查询结果减少三分之二。下界适用于题设的线性双表模型。这个比较不计公开索引、掩码和离线计算成本。

复现包 SHA-256 为 `4a0e8e9072539550bc162cbc42b29b0d60f431995ffc8b101cc6db16b1ce1c50`。
