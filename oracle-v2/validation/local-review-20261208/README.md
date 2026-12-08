# 本次独立本地复核

该目录与 Harbor 容器运行分别记录。它验证可执行参考解和评分器，不包含正式模型试跑。

- [local_recheck.json](local_recheck.json)：仅复制公开输入与 solution 到临时目录重跑三个参考程序；三个正确答案接受，三个空对象及三个缺失文件均拒绝。实测约 Clique32 1.887 秒、MinRank 0.763 秒、子集和 3.951 秒（含 C++ 编译）；时间依赖运行机器。
- [verifier_edge_audit.json](verifier_edge_audit.json)：17 项针对性错误提交全部拒绝，涵盖数学错误、重复索引、越界、错误类型和数量；并核对 public/environment/tests 中的四个输入文件字节一致。

本地复核不提供 Docker 隔离保证。正式容器结果见 [Harbor 原始执行证据](../harbor-run-47966304995/README.md)。

