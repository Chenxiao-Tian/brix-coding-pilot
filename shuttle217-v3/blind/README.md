# Shuttle-217 v3 · 盲测题目

[下载独立盲测包 Shuttle217_v3_Blind.zip](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/shuttle217-v3/blind/Shuttle217_v3_Blind.zip)

两台服务器各持有一份数据。每条公开查询只允许每台服务器从左右两张表各读取一个数据块，再做一次异或。请设计两张表，每张最多 3,906 格，覆盖全部 23,436 条查询。只要符合约束，任何正确答案均可通过。

**复测时只发下载后的 ZIP。** 仓库其他目录含解答。将 ZIP 解压到空目录，使用 Python 3.10 或更新版本，按下方英文题面生成 `answer.json`，再运行判题器。

```sh
unzip Shuttle217_v3_Blind.zip -d trial
cd trial
python3 check.py answer.json
```

盲测包 SHA-256 为 `7120b3ec717fcf1b5bdbf2fe9328a2a632988cfb8f3f0e5c7ba665b66044d8d0`。

---

# Shuttle-217 v3 | Two-read preprocessing for XOR shares

A service evaluates a fixed vocabulary of public linear queries on a
secret-shared database. Offline memory is limited. On each online request,
each server may read one block from each of two local memory banks and XOR
the two blocks. Design the two banks so that every requested query works.

The task is a synthetic preprocessing problem. No private database, keys,
network connection or external service are needed.

## Mathematical task

The database has 217 equal-length binary blocks numbered 0 through 216.
A 217-bit mask m specifies the XOR of the blocks selected by its set bits.
The zero mask gives an all-zero block. A server fills its banks by evaluating
the masks on its own share of the database.

The file `queries.json` is an array of 23,436 distinct nonzero masks. The
vocabulary has deliberate structure. Its order is irrelevant. At least one
valid design exists.

Return two lists L and R of masks such that

* 1 ≤ |L| ≤ 3,906 and 1 ≤ |R| ≤ 3,906.
* For each query q in the file there are indices i and j with
  **L[i] XOR R[j] = q**.

Use bitwise XOR without carries. Reuse of a cell across requests is
unlimited. Different queries may use the same i or the same j. Additional
unrequested XORs are harmless. Masks in the banks need not occur among the
queries. Zero and duplicates are allowed, but every entry consumes a cell.
No minimality proof, assignment table or particular solution is required.

For example, in a four-block miniature, L = [0000, 1101] and
R = [0010, 1110] cover the requests 0010, 1111 and 0011. The unused
pair produces 1110. The actual input and output use the hexadecimal
format below.

## Files and verdict

Each mask is a JSON string containing exactly 55 lowercase hexadecimal
digits. The most significant digit ranges from 0 to 1. The rightmost bit
selects block 0. There is no prefix. The input SHA-256 is

    ae1acebe90c3276e1fb36149932f74fd2ade246b176c56132e0d69ac6a2a6e82

Submit a UTF-8 file named `answer.json`, an object with exactly two
members named `left` and `right`. Their values are the two arrays of
masks. Duplicate object keys are invalid. The following illustrates only
the syntax, not a solution.

```json
{
  "left": ["0000000000000000000000000000000000000000000000000000000"],
  "right": ["0000000000000000000000000000000000000000000000000000001"]
}
```

Run the exact local checker with Python 3.10 or later.

```sh
python3 check.py answer.json
```

Only full coverage under both bank limits passes. There is no partial credit.
The checker accepts every legal design, in any order.

## Why the mask test suffices

For database shares X and Y, the database is their blockwise XOR. If
q = a XOR b, each server combines the two cached blocks for a and b on
its own share. XORing the servers' outputs gives precisely the requested
linear combination on X XOR Y. Conversely, if the masks disagree at any
coordinate, a database with a single nonzero block at that coordinate
distinguishes them. The test therefore holds for all block lengths and all
databases. The privacy of a full protocol is outside this task.
