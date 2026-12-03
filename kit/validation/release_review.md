# v3 发布前有限审查

2026-12-01。审查对象：evaluate_v3.py、suite_probe.py、probes_v3.py、rubric_v3.md、validate.py。未修改交付目录。

## 必修：输入读取在 try 外，破坏 CLI 状态契约

运行 `evaluate_v3.py --patch <不存在的文件>` 时，report 初始化中的 digest(patch) 直接抛 FileNotFoundError。观察结果：退出码1、stdout为空、stderr为异常堆栈。这与文件声明的 1=已完成FAIL、2=NOT_GRADED及结构化JSON契约不符。

复现收据：missing_patch_v3_outcome.json。

建议把文件读取与摘要计算纳入错误捕获，确保无法读取/应用的输入产生 NOT_GRADED、退出2和有error_phase的JSON。validate.py依赖JSON，所以这也避免其遭遇无法解析的输出后直接中断。

## 应区分：确定的候选语法错误与运行环境未能评分

构造参考v2补丁加一处 anytree/__init__.py 语法错误，补丁可成功应用。当前行为：original_behavior_checks 阶段捕获子进程退出并返回NOT_GRADED、退出2。

这是确定的候选代码错误，而不是未知基础设施故障。若将来计算能力指标时排除NOT_GRADED，将排除本该算失败的作答。当前试点不声称模型通过率，尚未产生这类统计误报，但状态应预先澄清。

复现补丁：syntax_error.patch；收据：syntax_error_v3_outcome.json。

建议将明确由候选代码产生的SyntaxError/ImportError保留为候选FAIL或独立candidate_execution_error；真正环境/评分器故障保留NOT_GRADED。避免通过错误日志关键词笼统匹配，可在受控子进程做结构化编译/导入预检。

## 新测试回放：实现合理，边界已诚实记录

- 冻结公共测试以test_public模块名加载，通常发现的原始测试也使用同样ID，排除两个原始public ID是有效的。
- 同一原始ID下的测试编辑会同时被排除，但rubric和输出已明确要求人工diff审阅。这是清楚标示的覆盖边界，不是错误。
- 新ID失败不能自动证明测试质量；代码仅把回放作为E3证据，未自动赋予分数，处理正确。
- 用新ID数量作硬门槛将误杀合法编辑已有测试的提交，不建议这样改。

## B8：机器证据与描述应一致

changed_test_files可证明tests目录有Python文本变化，不能证明实际增加了可执行回归覆盖。注释变化或辅助文件变化同样会让列表非空。当前E3人工检查已承担实质覆盖判断，因此无需增加实现形态约束；建议将B8描述限定为“测试区域有改动，冻结公共suite与提交suite运行成功”，将“具有实际回归意义”留给E3。

unittest.wasSuccessful允许全部skip和expectedFailure。现有记录已保留相应数量，汇报时应避免把“suite成功”写成“每项测试均实际通过”。必要时增补non-skipped计数，不要以测试数量代替质量。

## 新探针与校准器

- 新17项行为探针没有绑定参考实现名字或diff。
- renderer使用至多2次成功取值，且同时检查首子节点前缀及完整输出，避免用恰好2的格式条件误杀合理实现。
- root stop的StopIteration继续为不计分诊断，避免未经题面说明扩展范围。
- validate.py将校准对照与fresh_C分开，fresh_C不参与calibration_matches，未把主动构造的校准集当模型通过率。
- 人工评审前自动PASS的composite=null，FAIL才为0，没有把机器通过误称为维护者批准。

此审查没有继续扩张anytree功能覆盖，主要检查状态与证据表达。
