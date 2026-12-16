# Prism-20 v3 · 盲测入口

[下载独立盲测包](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/prism20-v3/blind/Prism20_v3_Blind.zip)

只将 ZIP 文件交给求解者。建议下载后放入空目录，禁止访问仓库其余内容和外部答案。压缩包内含英文题面、公开输入和标准库判题器。

```sh
unzip Prism20_v3_Blind.zip
python3 check.py answer.json
```

ZIP 的 SHA-256 为 `97b7f42a2d8530437fa5685d0feb44c72fdc3417412f4af6cb495af459fe7450`。

---

# Prism-20 | Interpolating a vectorial bent function

Construct a map F from 20 bits to 10 bits. Its low bit is prescribed at
36,000 nonzero inputs. Every nonzero linear combination of its output
bits must be bent. Use the spread construction specified below, so that
the result has a compact, independently verifiable certificate.

This is a synthetic mathematical design problem. It does not involve a
deployed system. At least one valid certificate exists. The observed
positions form a structured sample. You may use both the positions and
their values. No prior choice of coordinates or generator is required
for the answer.

## Public input

Let V = F₂²⁰. A vector is an integer in [0,1048575]. Addition is bitwise
XOR. Bit i gives coordinate i, with position 0 the least significant.
The file `partial.bin` contains exactly 1,048,576 bytes with no header.
Read byte x at offset x, starting from zero.

| Byte | Requirement on the least significant bit of F(x) |
|---|---|
| 0x00 | zero |
| 0x01 | one |
| 0x02 | either value |

The origin has value 0. Among nonzero inputs, 17,964 are prescribed
zero, 18,036 are prescribed one, and 1,012,575 are free.

SHA-256 of partial.bin
```
5449c6779b2c7234705071174868a82291738e2078ca9ea0c0a75788a5dbbdf0
```

## Submit one file

`answer.json` is a JSON array of exactly 1,025 rows, each of the form

    [color, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10]

Use decimal JSON integers. A row defines a linear subspace over F₂.

1. Each color is 0 or 1. Exactly 513 rows have color 0 and 512 have color 1.
2. The ten vectors in each row are integers from 1 to 1,048,575 and must
   be linearly independent.
3. Every nonzero input belongs to **exactly one** of the subspaces.
4. The color of a row must agree with all prescribed values on its
   **nonzero** points. Overlap at the origin is expected and ignored.

Any certificate satisfying these four tests is accepted, in any row or
basis order. Different completions on the free inputs are allowed.
Submit no other data in the JSON. The local checker is exact and needs
only Python 3.10+.

```sh
python3 check.py answer.json
```

## How the certificate defines F

Give the first 512 rows of color 0 the labels 0, 2, …, 1022 in their
submission order. Give the last such row label 0. Label the 512 rows of
color 1 by 1, 3, …, 1023. Set F(0) = 0. At every nonzero point, F(x) is
the 10-bit label of its row. Thus no additional output table is needed.

For any nonzero 10-bit mask a, the sum of the 1,025 signs
(-1)^(a·label) is 1. Dots denote binary inner products. The Walsh sum

    W(a,u) = sum over x in V of (-1)^(a·F(x) + u·x)

equals 1 + 1023 = 1024 for u = 0. For u ≠ 0, exactly one row lies in
the hyperplane perpendicular to u. Indeed each row contributes either
1,023 or 511 nonzero points to that hyperplane, whose total is 524,287.
In the Walsh sum the contained row contributes 1,023 times its label
sign. Every other row contributes minus its sign. Including the origin
gives ±1,024. This proves the required bent property for all 1,023
nonzero masks. A different type of construction without a spread
certificate is outside this task.
