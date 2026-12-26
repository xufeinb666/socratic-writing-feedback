"""HTML fragments for the Streamlit interface.

All learner/model-provided strings are escaped before interpolation.  The
interface only needs a browser; no client-side JavaScript is injected.
"""

from __future__ import annotations

import html
from typing import Iterable

from .models import FeedbackReport, Issue, TextMetrics
from .text_metrics import describe_lexis, describe_syntax, readability_band

LEVEL_NAMES = (
    ("L1", "定位", "NOTICE"),
    ("L2", "聚焦", "FOCUS"),
    ("L3", "尝试", "TRY"),
)


def _e(value: object) -> str:
    return html.escape(str(value), quote=True)


def _svg(name: str, size: int = 22) -> str:
    paths = {
        "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4Z"/><path d="m15 5 4 4"/>',
        "rhythm": '<path d="M4 19V9"/><path d="M9 19V5"/><path d="M14 19v-7"/><path d="M19 19V8"/><path d="M2 19h20"/>',
        "lexicon": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5Z"/><path d="M4 5.5v16"/><path d="M8 7h8"/><path d="M8 11h6"/>',
        "read": '<circle cx="12" cy="12" r="3"/><path d="M2.5 12s3.5-6.5 9.5-6.5S21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/>',
        "shield": '<path d="M12 3 4.5 6v5.2c0 4.6 3.2 7.9 7.5 9.8 4.3-1.9 7.5-5.2 7.5-9.8V6Z"/><path d="m8.7 12 2.2 2.2 4.4-4.6"/>',
        "lock": '<rect x="5" y="10" width="14" height="10" rx="2.3"/><path d="M8.5 10V7.5a3.5 3.5 0 0 1 7 0V10"/><path d="M12 14v2.5"/>',
        "spark": '<path d="m12 2.8 2.1 5.9 6.1 2.1-6.1 2.1-2.1 5.9-2.1-5.9-6.1-2.1 6.1-2.1Z"/><path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8Z"/>',
        "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    }
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths.get(name, "")}</svg>'
    )


def brand_mark_svg(size: int = 48) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" role="img" aria-label="Socratic Writing Feedback">'
        '<rect x="1" y="1" width="46" height="46" rx="15" fill="#17332D"/>'
        '<path d="M13 16.5c0-3 2.4-5.5 5.5-5.5h11c3.3 0 6 2.6 6 6v6.8c0 3.3-2.7 6-6 6H23l-6.6 5v-5.3c-2.1-.7-3.4-2.7-3.4-5Z" fill="#FFF9EF"/>'
        '<path d="M17.9 19.1c.3-3.1 2.5-5.1 5.6-5.1 3 0 5.2 1.8 5.2 4.5 0 1.9-.9 3-2.7 4.1-1.4.8-1.9 1.4-1.9 2.8v.6" stroke="#17332D" stroke-width="2.8" stroke-linecap="round" fill="none"/>'
        '<circle cx="24.2" cy="31" r="1.9" fill="#C65B3C"/>'
        '<circle cx="38" cy="10" r="4" fill="#E7A94C"/>'
        "</svg>"
    )


def render_sidebar_brand() -> str:
    return (
        '<div class="brand">'
        f'<div class="brand-mark">{brand_mark_svg(48)}</div>'
        '<div><div class="brand-name">Socratic</div>'
        '<div class="brand-sub">Writing Feedback</div></div></div>'
        '<p class="brand-tagline">不替你改写，陪你看见。<br>一个把二语习得理论写进提示词的写作工作台。</p>'
    )


def render_sidebar_note(mode_label: str, env_key_found: bool, env_var: str) -> str:
    key_note = (
        f'<span class="dot-ok"></span>已检测到环境变量或 Secrets 中的 {_e(env_var)}，可留空直接使用。'
        if env_key_found
        else "Key 仅保留在当前会话，不写入文件、不写入日志。"
    )
    return (
        f'<div class="privacy-card"><div class="privacy-title">{_svg("shield", 17)} 隐私与边界</div>'
        "<p>离线演示完全在本地运行。实时模式只把你提交的文本发送给你选择的模型服务商；"
        "本工具不保存作文，也不用于评分或高利害决策。</p>"
        f'<div class="privacy-small">{key_note}</div></div>'
        f'<div class="side-version">SOCRATIC WRITING FEEDBACK · v1.0<br>{_e(mode_label)}</div>'
    )


def render_hero() -> str:
    return """
<section class="hero">
  <div class="hero-copy">
    <div class="eyebrow"><span class="eyebrow-mark"></span>SLA-INFORMED FORMATIVE FEEDBACK</div>
    <h1>不替你改写，<br>陪你<span class="hero-accent">看见</span>。</h1>
    <p class="hero-lead">一个把 <strong>Swain 的输出假说</strong>与 <strong>Schmidt 的注意假说</strong>写进提示词的英语写作工作台。先看见，再修改；答案始终属于你。</p>
    <div class="theory-chips">
      <span class="theory-chip chip-a">Swain · 输出假说</span>
      <span class="theory-chip chip-b">Schmidt · 注意假说</span>
      <span class="theory-chip chip-c">Wood et al. · 支架</span>
    </div>
  </div>
  <div class="hero-art" aria-hidden="true">
    <div class="ladder-card">
      <div class="ladder-head"><span>THE HINT LADDER</span><span class="ladder-dots">•••</span></div>
      <div class="rung rung-1"><div class="rung-badge">L1</div><div><b>Notice</b><small>“Where does your eye pause?”</small></div></div>
      <div class="rung-line"></div>
      <div class="rung rung-2"><div class="rung-badge">L2</div><div><b>Focus</b><small>“Which rule is at work here?”</small></div></div>
      <div class="rung-line"></div>
      <div class="rung rung-3"><div class="rung-badge">L3</div><div><b>Try</b><small>“How will you test your idea?”</small></div></div>
      <div class="answer-lock"><span class="lock-icon">__LOCK__</span><span>The answer stays yours.</span></div>
    </div>
    <div class="art-seal"><span>NOTICE</span><b>唤醒<br>注意</b></div>
  </div>
</section>
""".replace("__LOCK__", _svg("lock", 18))


def render_composer_header(engine_note: str) -> str:
    return (
        '<div class="composer-head">'
        '<div><div class="section-kicker">COMPOSE · 写作输入</div>'
        '<h2>从这一稿开始，而不是从范文开始。</h2></div>'
        f'<div class="composer-status"><span class="status-dot"></span>{_e(engine_note)}</div>'
        "</div>"
    )


def render_composer_footer(word_count: int) -> str:
    return (
        '<div class="composer-meta">'
        f'<span class="meta-strong">{word_count} 个词</span>'
        '<span class="meta-divider"></span>'
        "<span>本地先算指标，再按需调用 AI</span>"
        '</div>'
    )


def render_principles() -> str:
    cards = [
        (
            "01",
            "输出先行",
            "OUTPUT FIRST",
            "先完成自己的表达，才有可被注意、可被修改的输出。学生始终是作者，AI 不代笔。",
            "Swain (1985, 1995)",
            "coral",
        ),
        (
            "02",
            "注意驱动",
            "NOTICING",
            "用原文锚点与苏格拉底式问题，把注意力引向形式、意义与读者效果之间的联系。",
            "Schmidt (1990, 2001)",
            "teal",
        ),
        (
            "03",
            "支架渐隐",
            "CONTINGENT SUPPORT",
            "提示只在需要时逐级增加：先定位，再检索规则，最后自主检验。答案永远留给学习者。",
            "Wood et al. (1976); Vygotsky (1978)",
            "gold",
        ),
    ]
    inner = "".join(
        f'<article class="principle-card p-{tone}">'
        f'<div class="principle-top"><span class="principle-num">{num}</span><span class="principle-arrow">{_svg("arrow", 18)}</span></div>'
        f'<div class="principle-title"><h3>{title}</h3><span>{en}</span></div>'
        f"<p>{body}</p><div class=\"principle-theory\">{theory}</div></article>"
        for num, title, en, body, theory, tone in cards
    )
    return (
        '<section class="principles">'
        '<div class="principles-head"><span class="section-kicker">WHY SOCRATIC?</span>'
        "<h2>不是润色器，而是认知支架。</h2></div>"
        f'<div class="principle-grid">{inner}</div></section>'
    )


def render_report_header(report: FeedbackReport) -> str:
    if report.guardrail.passed:
        guard = (
            '<div class="guard-card guard-pass">'
            f'<div class="guard-icon">{_svg("shield", 24)}</div>'
            '<div><b>规则筛查通过</b><small>未发现直接给答案的措辞</small></div></div>'
        )
    else:
        guard = (
            '<div class="guard-card guard-fixed">'
            f'<div class="guard-icon">{_svg("shield", 24)}</div>'
            f'<div><b>已拦截 {report.guardrail.withheld_count} 处直接提示</b><small>相关内容已替换为安全的引导</small></div></div>'
        )
    meta = (
        f'<span class="meta-pill pill-level">{_e(report.cefr)} · 自评参照</span>'
        f'<span class="meta-plain">{_e(report.genre)}</span>'
        f'<span class="meta-dot"></span>'
        f'<span class="meta-plain">{_e(report.engine_label)}</span>'
    )
    return (
        '<header class="report-header">'
        f'<div class="report-title"><div class="eyebrow"><span class="eyebrow-mark"></span>FEEDBACK WORKSPACE · 反馈工作台</div>'
        f"<h1>{_e(report.title)}</h1><div class=\"meta-row\">{meta}</div></div>"
        f"{guard}</header>"
    )


def render_metrics_intro() -> str:
    return (
        '<div class="section-intro">'
        '<div><div class="section-kicker">LANGUAGE PROFILE · 语言档案</div>'
        "<h2>先用数字，看清这一稿的轮廓。</h2></div>"
        '<div class="local-badge"><span class="local-dot"></span>Python + Textstat · 本地确定性计算</div>'
        "</div>"
    )


def render_metric_cards(metrics: TextMetrics) -> str:
    m = metrics
    longest = max(m.sentence_word_counts) if m.sentence_word_counts else 0
    long_pct = m.long_sentence_ratio * 100
    band = readability_band(m.flesch_reading_ease)
    cards = [
        (
            "ink",
            "pen",
            "文本体量",
            "TEXT VOLUME",
            f"{m.word_count}",
            "词",
            [f"{m.sentence_count} 句", f"最长 {longest} 词"],
            "这一稿的产出规模，不是质量评分。",
        ),
        (
            "coral",
            "rhythm",
            "句法复杂度",
            "SYNTACTIC COMPLEXITY",
            f"{m.mean_sentence_length:.1f}",
            "词 / 句",
            [f"≥25 词长句 {long_pct:.1f}%", f"句长 SD {m.sentence_length_sd:.1f}"],
            "表层句长线索，不等于句法成熟度。",
        ),
        (
            "teal",
            "lexicon",
            "词汇丰富度",
            "LEXICAL RICHNESS",
            f"{m.mtld:.1f}",
            "MTLD",
            [f"MATTR-50  {m.mattr:.3f}"],
            "对文本长度相对稳健的词汇多样性指标。",
        ),
        (
            "gold",
            "read",
            "可读性",
            "READABILITY · TEXTSTAT",
            f"{m.flesch_reading_ease:.1f}",
            "FRE",
            [f'<span class="band-chip">{_e(band)}</span>', f"FKGL {m.flesch_kincaid_grade:.1f}"],
            "基于英文母语常模，对二语文本仅作描述。",
        ),
    ]
    out: list[str] = []
    for tone, icon, label, en, value, unit, chips, note in cards:
        chip_html = "".join(
            chip if chip.startswith("<span") else f"<span>{_e(chip)}</span>" for chip in chips
        )
        out.append(
            f'<article class="metric-card tone-{tone}">'
            f'<div class="metric-head"><span class="metric-icon">{_svg(icon, 21)}</span>'
            f'<span class="metric-index">{en}</span></div>'
            f'<div class="metric-label">{label}</div>'
            f'<div class="metric-value">{_e(value)}<span class="metric-unit">{_e(unit)}</span></div>'
            f'<div class="metric-chips">{chip_html}</div>'
            f'<p class="metric-note">{_e(note)}</p></article>'
        )
    return '<div class="metric-grid">' + "".join(out) + "</div>"


def render_rhythm_panel(metrics: TextMetrics) -> str:
    counts = list(metrics.sentence_word_counts)
    if not counts:
        return ""
    scale = max(max(counts), 25)
    ref = 25 / scale * 100
    bars = []
    for index, count in enumerate(counts, start=1):
        height = count / scale * 100
        kind = "long" if count >= 25 else "normal"
        bars.append(
            f'<div class="bar-col" title="第 {index} 句 · {count} 词">'
            f'<div class="bar {kind}" style="--h:{height:.2f}%"></div>'
            f'<span class="bar-val">{count}</span></div>'
        )
    axis = "".join(f"<span>{i}</span>" for i in range(1, len(counts) + 1))
    notes = describe_syntax(metrics)
    note_html = "".join(f'<span class="rhythm-tag">{_e(note)}</span>' for note in notes)
    return (
        '<section class="panel rhythm-panel">'
        '<div class="panel-head"><div><div class="section-kicker">SENTENCE RHYTHM</div>'
        "<h3>句子节奏</h3></div>"
        '<div class="chart-legend"><span><i class="legend-dot normal"></i>一般句长</span>'
        '<span><i class="legend-dot long"></i>≥25 词</span>'
        '<span><i class="legend-dash"></i>25 词参考线</span></div></div>'
        f'<div class="rhythm-chart" style="--ref:{ref:.2f}%">'
        f'<div class="rhythm-plot"><div class="ref-line"></div>{"".join(bars)}</div>'
        f'<div class="rhythm-axis">{axis}</div></div>'
        f'<div class="rhythm-foot"><span class="rhythm-foot-label">节奏速读</span>{note_html}</div>'
        "</section>"
    )


def render_reading_guide(metrics: TextMetrics) -> str:
    syntax = describe_syntax(metrics)
    lexis = describe_lexis(metrics)
    band = readability_band(metrics.flesch_reading_ease)
    return (
        '<aside class="panel guide-panel">'
        '<div class="section-kicker">READ IT LIKE A RESEARCHER</div>'
        "<h3>如何读这些数字？</h3>"
        '<div class="guide-list">'
        '<div class="guide-item"><span class="guide-num">1</span><div><b>描述这一稿，不是给人贴标签</b>'
        "<p>它反映当前文本与写作情境，不是二语水平证书，也不该被用来排名或自动打分。</p></div></div>"
        '<div class="guide-item"><span class="guide-num">2</span><div><b>没有“越高越好”的指标</b>'
        "<p>长句多不等于句法成熟，词汇多样也不自动意味着表达更精确；体裁、题目与长度都会影响数值。</p></div></div>"
        '<div class="guide-item"><span class="guide-num">3</span><div><b>可读性公式不是二语习得常模</b>'
        "<p>Flesch 与 FKGL 源自英文母语文本。这里用 Textstat 呈现，只作为文本表面的粗略透镜。</p></div></div>"
        "</div>"
        f'<div class="guide-summary"><span class="guide-summary-title">这一稿的速读</span>'
        f"<p>句法上，平均句长 {metrics.mean_sentence_length:.1f} 词，{_e(syntax[0])}，{_e(syntax[1])}，{_e(syntax[2])}。"
        f"词汇上，MTLD 为 {metrics.mtld:.1f}，{_e(lexis[0])}；MATTR-50 为 {metrics.mattr:.3f}。"
        f"可读性 FRE 为 {metrics.flesch_reading_ease:.1f}，落在英文母语常模的“{_e(band)}”区间，FKGL 约 {metrics.flesch_kincaid_grade:.1f}。</p></div>"
        "</aside>"
    )


def render_annotated_essay(report: FeedbackReport) -> str:
    essay = report.essay
    spans: list[tuple[int, int, int]] = []
    for index, issue in enumerate(report.issues):
        if issue.span is not None:
            spans.append((issue.span[0], issue.span[1], index))
    spans.sort()
    pieces: list[str] = []
    cursor = 0
    for start, end, index in spans:
        if start < cursor:
            continue
        pieces.append(html.escape(essay[cursor:start], quote=False))
        pieces.append(
            f'<mark class="notice-mark mark-{index % 4}" title="注意点 {index + 1}：{_e(report.issues[index].category)}">'
            f'{html.escape(essay[start:end], quote=False)}<sup class="mark-index">{index + 1}</sup></mark>'
        )
        cursor = end
    pieces.append(html.escape(essay[cursor:], quote=False))
    annotated = "".join(pieces)
    paragraphs = []
    for block in annotated.split("\n\n"):
        block = block.strip()
        if block:
            paragraphs.append("<p>" + block.replace("\n", "<br>") + "</p>")
    body = "".join(paragraphs)
    return (
        '<div class="essay-paper">'
        '<div class="paper-head"><div><div class="section-kicker">YOUR ORIGINAL TEXT</div>'
        "<h3>原稿 · 带着标记重读</h3></div>"
        '<span class="paper-tag">保持原样</span></div>'
        f'<div class="paper-body">{body}</div>'
        '<div class="paper-foot"><span class="paper-foot-mark"></span>彩色标记是值得停留的位置，不是标准答案。编号对应右侧提示卡。</div>'
        "</div>"
    )


def render_hints_intro() -> str:
    return (
        '<div class="section-intro hints-intro">'
        '<div><div class="section-kicker">GRADUATED HINTS · 阶梯提示</div>'
        "<h2>把注意力，逐级放回句子里。</h2>"
        '<p class="intro-copy">每一级只多给一点。先在心里回答，再决定是否解锁下一级。</p></div>'
        "</div>"
    )


def render_issue_header(issue: Issue, index: int, unlocked: int) -> str:
    level_pills = []
    for level in range(1, 4):
        state = "on" if level <= unlocked else "off"
        level_pills.append(f'<span class="meter-pill {state}">L{level}</span>')
    return (
        '<div class="issue-head">'
        f'<div class="issue-number">{index + 1:02d}</div>'
        f'<div class="issue-title"><div class="section-kicker">POINT TO NOTICE</div><h3>{_e(issue.category)}</h3></div>'
        f'<div class="level-meter" title="已解锁提示层级">{"".join(level_pills)}</div>'
        "</div>"
        f'<blockquote class="issue-excerpt"><span class="excerpt-quote">“</span>{_e(issue.excerpt)}<span class="excerpt-quote">”</span></blockquote>'
        f'<p class="issue-why"><span class="why-label">为什么值得注意</span>{_e(issue.rationale)}</p>'
    )


def render_hint(level: int, text: str) -> str:
    code, name, en = LEVEL_NAMES[level - 1]
    return (
        f'<div class="hint rung-{level}">'
        f'<div class="hint-head"><span class="hint-code">{code}</span><span class="hint-name">{name}</span><span class="hint-en">{en}</span></div>'
        f'<p class="hint-text">{_e(text)}</p></div>'
    )


def render_hint_footer(current_level: int) -> str:
    if current_level >= 3:
        return (
            '<div class="hint-complete">'
            f'<span>{_svg("spark", 19)}</span>'
            "<div><b>三级提示已全部打开。</b><span>现在，试着自己修改这一处，并说出你的理由。</span></div></div>"
        )
    return '<div class="hint-pause">先停十秒，在心里回答当前这一级，再决定是否继续。</div>'


def render_guard_footnote(report: FeedbackReport) -> str:
    if report.guardrail.passed:
        text = (
            "本报告经结构化约束与规则筛查，未发现直接给答案的措辞。"
            "筛查是兜底而非语义证明；教师可结合原文复核提示的适切性。"
        )
    else:
        text = (
            f"已检测到 {report.guardrail.withheld_count} 处过于直接的生成内容，"
            "并替换为不泄露答案的安全提示。规则筛查不能替代教师专业判断。"
        )
    return (
        '<div class="guard-footnote">'
        f'<span class="guard-footnote-icon">{_svg("shield", 17)}</span>'
        f"<span><b>关于“答案泄漏”防护：</b>{_e(text)}</span></div>"
    )


def render_reflection_intro() -> str:
    return (
        '<div class="section-kicker">REFLECT · 元认知反思</div>'
        "<h2>停一停，<br>说说你为什么这样改。</h2>"
        '<p class="intro-copy">这些问题没有标准答案，也不需要交给 AI 评分。把理由说出来，\u201c看见\u201d才更可能成为你自己的策略。</p>'
    )


def render_reflection_cards(report: FeedbackReport) -> str:
    tones = ("coral", "teal", "gold")
    cards = []
    for index, prompt in enumerate(report.reflections):
        tone = tones[index % len(tones)]
        cards.append(
            f'<article class="reflection-card r-{tone}">'
            f'<div class="reflection-index">{index + 1:02d}</div>'
            f'<div class="reflection-body"><span class="focus-tag">{_e(prompt.focus)}</span>'
            f"<p>{_e(prompt.question)}</p></div></article>"
        )
    return '<div class="reflection-list">' + "".join(cards) + "</div>"


def render_notes_header() -> str:
    return (
        '<div class="notes-head"><span class="notes-icon">__PEN__</span>'
        '<div><div class="section-kicker">YOUR TURN · 轮到你输出</div>'
        "<h3>把想法留下来</h3>"
        '<p>这里的文字只保存在当前浏览器会话中，不会发送给模型，也不会写入服务器文件。</p></div></div>'
    ).replace("__PEN__", _svg("pen", 21))


def render_strengths(report: FeedbackReport) -> str:
    items = "".join(f"<li>{_e(strength)}</li>" for strength in report.strengths)
    return (
        '<aside class="strengths-strip"><div class="strengths-head">'
        '<span class="strengths-icon">__SPARK__</span>'
        '<div><div class="section-kicker">WHAT IS ALREADY WORKING</div><h3>你已经做得好的地方</h3></div></div>'
        f"<ul>{items}</ul></aside>"
    ).replace("__SPARK__", _svg("spark", 21))
