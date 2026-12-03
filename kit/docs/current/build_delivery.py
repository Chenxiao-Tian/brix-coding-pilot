"""Build the two outward-facing PDF documents (WeasyPrint 70.0).

Requires Noto Sans CJK SC and a Latin sans/mono font. This is a documentation
build tool, not a solver or evaluator dependency. Run from any directory.
"""
from pathlib import Path
import html
import re

from weasyprint import HTML

HERE = Path(__file__).resolve().parent

STYLE = r"""
@page {
  size: A4;
  margin: 15mm 17mm 15mm;
  @bottom-left { content: "CHENXIAO  /  ENGINEERING DATA PILOT"; font-family: sans-serif; font-size: 7.2pt; color: #607286; }
  @bottom-right { content: "v4  ·  03 DEC 2026   |   " counter(page) " / " counter(pages); font-family: sans-serif; font-size: 7.2pt; color: #607286; }
}
* { box-sizing: border-box; }
body { color: #172d42; font-family: 'Noto Sans CJK SC', 'DejaVu Sans', sans-serif; font-size: 9.1pt; line-height: 1.62; margin: 0; }
h1, h2, h3, p, ul, table { margin-top: 0; }
h1 { font-size: 23.5pt; line-height: 1.3; letter-spacing: -.4pt; margin-bottom: 3.7mm; font-weight: 700; }
h2 { font-size: 12pt; line-height: 1.35; margin: 5mm 0 2.1mm; font-weight: 700; }
h3 { font-size: 10pt; margin: 3mm 0 1mm; }
p { margin-bottom: 2.1mm; }
a { color: #087e8b; text-decoration: none; }
code, pre { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.1pt; }
code { color: #205970; }
pre { background: #eef4f7; border-left: 3px solid #0b8891; padding: 2.4mm 3mm; line-height: 1.5; white-space: pre-wrap; margin: 2.6mm 0; }
table { width: 100%; border-collapse: collapse; font-size: 8.5pt; line-height: 1.5; margin: 2mm 0 3mm; }
th { background: #172d42; color: white; text-align: left; padding: 2mm 2.3mm; font-weight: 600; }
td { padding: 2mm 2.3mm; border-bottom: .5pt solid #dce5eb; vertical-align: top; }
tr:nth-child(even) td { background: #f7f9fb; }
.eyebrow { color: #087e8b; font-size: 8.2pt; letter-spacing: 1pt; font-weight: 700; margin-bottom: 3.4mm; }
.meta { color: #53687b; font-size: 8.4pt; margin-bottom: 3.5mm; }
.lead { font-size: 10.3pt; line-height: 1.65; }
.status { padding: 2.5mm 3mm; background: #eaf6f4; border-left: 3px solid #168a79; font-size: 8.8pt; margin-bottom: 4mm; }
.muted { color: #596e80; }
.small { font-size: 7.7pt; line-height: 1.55; }
.callout { background: #eef4f7; padding: 3.5mm 4mm; margin: 3mm 0; border-radius: 2mm; }
.callout p:last-child { margin-bottom: 0; }
.numbers { display: table; width: 100%; margin: 1mm 0 2.5mm; }
.metric { display: table-cell; width: 50%; vertical-align: top; }
.metric strong { color: #087e8b; font-size: 28pt; font-weight: 700; line-height: 1.2; }
.metric.bad strong { color: #b96541; }
.metric span { display: block; font-size: 8.2pt; margin-top: .8mm; }
.page-break { break-before: page; }
ul { padding-left: 4.8mm; margin-bottom: 2mm; }
li { margin-bottom: 1.1mm; }
.file { font-family: 'DejaVu Sans Mono', monospace; font-size: 7.7pt; white-space: nowrap; }
.source { font-size: 7.1pt; color: #5f7180; line-height: 1.5; }
.english { font-family: 'DejaVu Sans', sans-serif; font-size: 8.8pt; line-height: 1.43; }
.english h1 { font-size: 21pt; line-height: 1.2; margin-bottom: 2.7mm; }
.english h2 { font-size: 10.4pt; margin-top: 3.8mm; margin-bottom: 1.4mm; }
.english p { margin-bottom: 1.9mm; }
.english li { margin-bottom: 1.6mm; }
.english code, .english pre { font-size: 7.6pt; }
.english .source { font-size: 7.1pt; }
"""

CN = r"""
<div class="eyebrow">BRIX  /  CODE DATA PILOT</div>
<h1>一份能复现、能验收的<br>代码任务样本</h1>
<div class="meta">深层树遍历与惰性访问 · anytree 2.13.0 · 晨霄 · 2026-12-03</div>
<div class="status"><b>当前状态：</b>参考解与评分器已有实测证据；供 Alex 技术验收。人工终审与目标模型难度校准待完成。</div>

<h2>交付的具体问题</h2>
<p class="lead">从惰性适配器读取很深的树时，遍历、搜索和文本渲染会受到递归深度限制。修复必须兼顾按需读取：调用者只要第一项时，不应提前读完整棵树或整层兄弟节点。</p>
<p>本题在固定源码快照上要求保持节点身份、顺序、过滤与剪枝、深度约定、自定义渲染转换及异常行为。提交内容为实际代码补丁、可执行回归测试和简短说明。题面、参考解、判分器和验收证据已组成完整样本。</p>

<h2>最能说明价值的一个对照</h2>
<div class="callout">
<div class="numbers"><div class="metric"><strong>2</strong><span>参考解：首个子行前读取 2 个兄弟</span></div><div class="metric bad"><strong>128</strong><span>历史 C：首个子行前读完全部兄弟</span></div></div>
<p>同一条含 128 个兄弟节点的一次性流。两者返回根行后均尚未读取子节点；下一行时，参考解只保留所需的当前项和一个预读项，C 则提前列表化。</p>
</div>
<table><thead><tr><th style="width:44%">检查项</th><th>参考解 v2</th><th>历史提交 C</th></tr></thead><tbody>
<tr><td>提交自带测试</td><td>9 / 9 通过</td><td>19 / 19 通过</td></tr>
<tr><td>上游 pytest 回归</td><td>163 / 163 通过</td><td>163 / 163 通过</td></tr>
<tr><td>本题默认惰性读取门槛</td><td>通过</td><td>未通过 B7</td></tr>
</tbody></table>
<p class="small muted">两者还分别通过 720 条源码 doctest 与 160 条文档 doctest。这里体现的是可观察的集成要求；历史对照不用于推导目标模型通过率。</p>

<h2>Alex 验收时可以看什么</h2>
<table><thead><tr><th style="width:24%">层次</th><th>检查内容</th></tr></thead><tbody>
<tr><td>B1–B6 · 功能</td><td>深链、API 语义、渲染兼容性及冻结示例。</td></tr>
<tr><td>B7 · 边界行为</td><td>一次性流、兄弟预读、回调及访问器异常。</td></tr>
<tr><td>B8–B9 · 测试与完整性</td><td>公开复现与提交测试通过；改动测试实际执行；评分期间源码不被改写。</td></tr>
<tr><td>E1–E4 · 人工判断</td><td>活动路径空间、改动范围、有效回归和代码可维护性；包内提供证据及未签字验收表。</td></tr>
</tbody></table>
<p class="source">工单 brix-anytree-streaming-001 / 契约 4.0。证据：evidence/current/、evidence/audits/、reviewer/rubric_v4.md。本题参考公开 FrontierCode 的可合入性评估思路，由本项目独立编写。</p>

<div class="page-break"></div>
<div class="eyebrow">REVIEW GUIDE  /  VERSION 4.0</div>
<h1>先运行，再看证据，<br>最后作出验收判断</h1>
<div class="meta">一个样本 · 两个独立用途的压缩包 · 完整原始结果</div>

<h2>文件与使用方式</h2>
<table><thead><tr><th style="width:48%">文件</th><th>用途</th></tr></thead><tbody>
<tr><td class="file">Brix_Review_v4.zip</td><td>Alex 使用：含题面、源码、参考补丁、评分器、证据及复核入口。</td></tr>
<tr><td class="file">Brix_Candidate_v4.zip</td><td>求解者使用：只含题面、原始源码、公开测试及来源说明。</td></tr>
<tr><td class="file">Brix_Sample_EN_v4.pdf</td><td>一页英文样本卡，便于转交技术评审。</td></tr>
</tbody></table>
<p>解压 Review 包，进入根目录，用 Python 3.12 与 Git 运行：</p>
<pre>python3 -B review.py --output-dir ../brix_review_results</pre>
<p class="small">默认复核无需第三方 Python 包、无需联网。请使用新的空输出目录。完整上游回归另需安装包内固定测试依赖并加 <code>--full-upstream</code>；具体命令见 README。实测环境为 Linux / Python 3.12.16。</p>

<h2>可追溯的验证结果</h2>
<table><thead><tr><th style="width:26%">证据</th><th>本轮结果与含义</th></tr></thead><tbody>
<tr><td>来源一致性</td><td>33 个运行时源码文件及 LICENSE、METADATA，35 / 35 与本轮官方 PyPI wheel 字节一致；37 个 RECORD 哈希全部匹配。</td></tr>
<tr><td>参考解与替代解</td><td>参考解 v2、历史 B 各通过 15 项独立补充检查；支持不同正确实现。</td></tr>
<tr><td>评分器校准</td><td>22 / 22 个专门构造的协议对照符合预期；8 个历史校准案例及 C 保留分版本回放。</td></tr>
<tr><td>回归测试有效性</td><td>参考解新增 7 项测试迁移回原版后，5 项因目标行为失败、2 项兼容性通过；修复后 9 项提交测试全部通过。</td></tr>
</tbody></table>

<h2>v4 解决了哪些评审缺口</h2>
<p>补全公开惰性访问契约；区分普通输出与结构化判分结果；要求改动测试实际成功执行；保留合法的跳过、doctest 和自定义测试加载方式；保护公开测试，连同重命名来源一起检查。每项修订均有可复跑对照。旧题面、补丁与原始记录保留。</p>

<h2>本次结论与下一步</h2>
<p><b>这是一份可开展技术验收的代码任务样本。</b>自动通过后仍待 Alex 审阅 E1–E4；AI 辅助初审不代替人工签收。本轮未执行新的隔离目标模型试跑，因此不声称模型难度或训练收益。默认本地评审器用于可信样例，不提供任意代码的安全沙箱。</p>
<p>如方向合适，下一步确认接收格式、目标模型及运行预算，再按包内协议进行正式难度校准，并由 Brix 决定是否纳入当前批次。</p>
<p class="source">上游 Apache-2.0 许可证随源码保留。方法参考：cognition.com/frontiercode。源码来源：pypi.org/project/anytree/2.13.0/。未将公开官方基准、上游维护者背书或客户采纳作为本样本既成事实。</p>
"""


def inline(text):
    text = html.escape(text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\[([^]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    return text


def markdown_card(text):
    out, paragraph, bullet, code = [], [], False, None
    def flush():
        if paragraph:
            out.append('<p>'+inline(' '.join(paragraph))+'</p>')
            paragraph.clear()
    for line in text.splitlines():
        if line.startswith('```'):
            flush()
            if code is None:
                code = []
            else:
                out.append('<pre>'+html.escape('\n'.join(code))+'</pre>')
                code = None
            continue
        if code is not None:
            code.append(line)
            continue
        if not line.strip():
            flush()
            if bullet:
                out.append('</ul>'); bullet = False
            continue
        if line.startswith('# '):
            flush(); out.append('<h1>'+inline(line[2:])+'</h1>')
        elif line.startswith('## '):
            flush(); out.append('<h2>'+inline(line[3:])+'</h2>')
        elif line.startswith('- '):
            flush()
            if not bullet:
                out.append('<ul>'); bullet = True
            out.append('<li>'+inline(line[2:])+'</li>')
        else:
            paragraph.append(line)
    flush()
    if bullet:
        out.append('</ul>')
    return '\n'.join(out)


def write(name, body, klass=''):
    doc = '<!doctype html><html lang="'+('en' if klass else 'zh-CN')+'"><head><meta charset="utf-8"><title>'+name+'</title><style>'+STYLE+'</style></head><body class="'+klass+'">'+body+'</body></html>'
    source = HERE / (name+'.html')
    source.write_text(doc, encoding='utf-8')
    HTML(filename=str(source)).write_pdf(HERE/(name+'.pdf'))


if __name__ == '__main__':
    write('Brix_Overview_v4', CN)
    english = '<div class="eyebrow">BRIX  /  CODE DATA SAMPLE</div>'+markdown_card((HERE/'SAMPLE_CARD_EN.md').read_text())
    write('Brix_Sample_EN_v4', english, 'english')
    print('Built Brix_Overview_v4.pdf and Brix_Sample_EN_v4.pdf')
