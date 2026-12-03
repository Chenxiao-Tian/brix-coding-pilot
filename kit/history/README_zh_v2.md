# Brix 编码评测试点　深层树遍历与渲染

这是供 Katherine 和工程评审人员检查的完整包。交给编码助手时，请只给候选人压缩包，或本包的 candidate 目录。本报告和评审包包含答案或评分线索。源码的原始许可证和版本证据随包提供。

## 一次重放五份结果

解压后进入本目录，在有 Python 和 Git 的机器运行。核心评分只需标准库，实测环境为 Linux x86_64、CPython 3.12.14。

    python -B reviewer/regrade.py

程序逐一复制未改动的候选快照，应用一份补丁，重放冻结的六组检查，另列两项事后复核。两份盲做中，B 通过全部技术检查，A 会吞掉回调异常。初版参考解会提前取完宽分支，修订版已纠正。保存的原始门槛与补测请分别解读。

## 目录与使用

- candidate/ 是完整运行时、原始文件摘要、许可证、题面和两项公开测试。初始运行出现 RecursionError 是预期的故障复现。候选包中不含答案。
- reference/patch.diff 是首次封存的参考补丁。reference/patch_v2.diff 是通过补测的交付版本。两份都直接应用于原始快照。README_v2.md 和 v2_evidence.json 说明变更并保留读入 128 个兄弟节点的配对测试。
- reviewer/rubric.md 是观察盲做结果前确定的评分标准。grade.py 运行冻结的 22 个探针（六组）。posthoc_probe.py 对两项后来发现的问题作补充复核。controls.py 可重建两种人为制作的局部修复。evidence/ 保留原始结果和不知提交来源时的审阅分析。
- runs/A 和 runs/B 分别保存独立提交、评分及审阅。runs/PROTOCOL.md 说明作答条件、记录和局限。
- upstream_audit/ 包含 2.13.0 指定提交的上游测试、夹具、文档和指纹，以及精确测试依赖与重放命令。
- reviewer/storage_probe.py 是可选的内存诊断。它在应用了补丁的目录上测量一条深链，有限样本不能单独证明渐近复杂度。

## 复核一份新提交

    python -B reviewer/grade.py --patch reference/patch_v2.diff
    python -B reviewer/posthoc_probe.py --patch reference/patch_v2.diff
    python -B reviewer/controls.py --output-dir control-replay
    python -B upstream_audit/verify_release.py

替换 --patch 后的路径即可评新提交。评分需要执行提交中的 Python。随附程序适用于这些可信本地样例，生产部署需要隔离执行环境。自动满分代表可以进入代码评审。本次审阅有 AI 参与，上游维护者的合并意见尚待本人确认。
