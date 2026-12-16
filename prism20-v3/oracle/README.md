# Prism-20 v3 · Oracle 参考解

**评审专用，包含答案。** [下载完整复现包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/prism20-v3/oracle/Prism20_v3_Oracle.zip) · [主程序](solve.py) · [子空间枚举](planes.cpp) · [完整证书](answer.json) · [数学推导](SOLUTION.md)

参考程序从公开的 36,000 个指定值和它们的位置出发，构造 1,025 个带颜色的十维子空间。全部指定值都一致。冻结实例上含编译运行 3.36 秒。程序使用这个题族的采样结构，生成种子和参考答案都不参与求解。

## 复现

在 Linux 下解压完整包。求解和公开判题需要 Python 3.10 及以上版本和支持 C++17 的 G++。独立复核还需要 NumPy。

```sh
unzip Prism20_v3_Oracle.zip
cd Prism20_Oracle
python3 -B reference/solve.py public/partial.bin recovered.json
python3 -B public/check.py recovered.json
python3 -B tests/independent.py public/partial.bin recovered.json
```

预期结果为覆盖 1,048,575 个非零点，36,000 个指定值全部一致，零色和一色的子空间分别为 513 个和 512 个。答案允许换基、交换行序以及不同的合法补全。

## 解法要点

1. 枚举七个非零点全有记录且同色的三维子空间，共得到 6,012 个。
2. 对每个候选计算九个循环移位诱导的交替双线性型。在至少六个型上完全消失的有 136 个。其中 135 个能共同确定一个十维交替型空间。剩下一个偶然匹配会改变线性系统的秩，需要排除。
3. 用两张可逆矩阵的比恢复有限域标量作用，筛出 343 条与指定颜色相容的轨道，再识别两个坐标轴。
4. 枚举 Frobenius 幂对应的线性图像，三个指数各得到 341 个相容图像。加上两个轴，正好得到 1,025 个子空间。

完整包还包括生成器、两套判题器、10 个新实例的测试记录，以及针对全部 1,023 个非零输出掩码的 Walsh 变换复核。该方法针对本题有意设计的采样规律，换成均匀随机采样时未必成立。

ZIP 的 SHA-256 为 `6e112dd1a974edc305ec9dc37969d3717d779a99250b6c31b971767d9e0cfba0`。
