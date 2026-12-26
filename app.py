"""Socratic Writing Feedback — Streamlit entry point.

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

import os
from typing import Any

import streamlit as st

from socratic import ui
from socratic.demo import (
    DemoSampleNotFound,
    analyze_demo,
    get_demo_samples,
)
from socratic.engine import FeedbackEngine, FeedbackEngineError
from socratic.export import report_to_markdown
from socratic.llm import PROVIDERS, LLMError, OpenAICompatibleLLM, ProviderSpec
from socratic.models import FeedbackReport
from socratic.styles import APP_CSS
from socratic.text_metrics import EssayValidationError, count_words

APP_TITLE = "Socratic Writing Feedback"
MODE_DEMO = "离线演示"
MODE_DEEPSEEK = "DeepSeek API"
MODE_OPENAI = "OpenAI API"
MODE_TO_PROVIDER = {MODE_DEEPSEEK: "deepseek", MODE_OPENAI: "openai"}
CEFR_LEVELS = ["A2", "B1", "B2", "C1"]
GENRES = ["英语作文（通用）", "记叙文", "议论文", "说明文", "应用文", "学术写作"]
FEEDBACK_LANGUAGES = ["中文（简体）", "English"]
TAB_LABELS = ["01  语言档案", "02  阶梯提示", "03  反思复盘"]


def _secret(name: str) -> str:
    """Read an optional Streamlit Cloud secret without ever displaying it."""

    try:
        value = st.secrets.get(name, "")
        return str(value).strip() if value is not None else ""
    except Exception:
        return ""


def _environment_key(name: str) -> str:
    return (os.getenv(name, "") or "").strip() or _secret(name)


def _init_state() -> None:
    samples = get_demo_samples()
    default = samples[0]
    defaults: dict[str, Any] = {
        "view": "input",
        "report": None,
        "unlocked": [],
        "engine_choice": MODE_DEMO,
        "sample_picker": default["short_label"],
        "essay_text": default["text"],
        "essay_title": default["title"],
        "cefr_level": "B1",
        "genre": "英语作文（通用）",
        "feedback_language": "中文（简体）",
        "task_prompt": "",
        "attempt_text": "",
        "reflection_note": "",
        "deepseek_model": PROVIDERS["deepseek"].default_model,
        "openai_model": PROVIDERS["openai"].default_model,
        "deepseek_api_key": "",
        "openai_api_key": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _on_pick_sample() -> None:
    label = st.session_state.get("sample_picker")
    for sample in get_demo_samples():
        if sample["short_label"] == label:
            st.session_state.essay_text = sample["text"]
            st.session_state.essay_title = sample["title"]
            break


def _render_sidebar() -> tuple[str, ProviderSpec | None]:
    with st.sidebar:
        st.markdown(ui.render_sidebar_brand(), unsafe_allow_html=True)
        st.markdown('<div class="side-label">反馈引擎 · Engine</div>', unsafe_allow_html=True)
        choice = st.radio(
            "反馈引擎",
            options=[MODE_DEMO, MODE_DEEPSEEK, MODE_OPENAI],
            key="engine_choice",
            label_visibility="collapsed",
        )
        provider_spec: ProviderSpec | None = None
        key_found = False
        if choice == MODE_DEMO:
            st.markdown(
                '<div class="side-mode-note"><b>离线演示已开启。</b> 无需 API Key，'
                "内置两篇作者自写样例的完整分级反馈，指标会在本地实时计算。</div>",
                unsafe_allow_html=True,
            )
            mode_label = "离线演示模式"
            env_var = ""
        else:
            provider = MODE_TO_PROVIDER[choice]
            provider_spec = PROVIDERS[provider]
            env_value = _environment_key(provider_spec.env_var)
            key_found = bool(env_value)
            env_var = provider_spec.env_var
            st.markdown(
                f'<div class="side-mode-note"><b>{provider_spec.display_name} 实时模式。</b> '
                "将你的作文与分析指令发送到所选服务商；需要有效 API Key 和可用额度。</div>",
                unsafe_allow_html=True,
            )
            with st.expander("连接设置 · Connection", expanded=True):
                st.text_input(
                    "API Key",
                    type="password",
                    key=f"{provider}_api_key",
                    placeholder="sk-…（留空读取环境变量）",
                    help="Key 仅用于本次会话的 API 请求，不会被本应用写入文件或日志。",
                )
                st.text_input(
                    "模型名称",
                    key=f"{provider}_model",
                    help=f"默认：{provider_spec.default_model}。请填写你的账户实际可用的模型 ID。",
                )
                env_hint = (
                    f"已检测到 {provider_spec.env_var}，上方留空即可使用。"
                    if key_found
                    else f"也可通过环境变量或 Streamlit Secrets 设置 {provider_spec.env_var}。"
                )
                st.caption(env_hint)
            st.markdown('<div class="side-label">学习者参照 · Context</div>', unsafe_allow_html=True)
            st.selectbox("自评 CEFR 参照", options=CEFR_LEVELS, key="cefr_level")
            st.selectbox("体裁 / 任务类型", options=GENRES, key="genre")
            with st.expander("任务语境与反馈语言 · Optional"):
                st.text_area(
                    "写作任务说明（可选）",
                    key="task_prompt",
                    height=86,
                    placeholder="粘贴作文题目或情境，帮助 AI 判断交际目的……",
                )
                st.selectbox("反馈语言", options=FEEDBACK_LANGUAGES, key="feedback_language")
            mode_label = f"{provider_spec.display_name} 实时模式"

        st.markdown('<div class="side-label">边界 · Ethics</div>', unsafe_allow_html=True)
        st.markdown(
            ui.render_sidebar_note(mode_label, key_found, env_var),
            unsafe_allow_html=True,
        )
    return choice, provider_spec


def _run_analysis(choice: str, spec: ProviderSpec | None) -> None:
    essay = st.session_state.get("essay_text", "")
    if choice == MODE_DEMO:
        try:
            with st.spinner("正在本地计算语言档案，并整理三级提示……"):
                report = analyze_demo(essay)
        except EssayValidationError as exc:
            st.error(str(exc))
            return
        except DemoSampleNotFound:
            st.warning(
                "离线演示只内置了 2 篇示例作文的完整反馈，你可以在上方重新选择示例。"
                "如果想分析自己的作文，请在左侧把反馈引擎切换为 **DeepSeek API** 或 **OpenAI API**。"
            )
            return
    else:
        assert spec is not None
        provider = spec.id
        api_key = (
            st.session_state.get(f"{provider}_api_key", "").strip()
            or _environment_key(spec.env_var)
        )
        model = (
            st.session_state.get(f"{provider}_model", spec.default_model) or spec.default_model
        ).strip()
        try:
            with st.spinner("AI 正在先诊断、再搭建提示阶梯……通常需要 10–30 秒，请稍候。"):
                llm = OpenAICompatibleLLM(api_key=api_key, model=model, base_url=spec.base_url)
                engine = FeedbackEngine(llm, provider=provider, model=model)
                report = engine.analyze(
                    essay,
                    title=st.session_state.get("essay_title", ""),
                    cefr_level=st.session_state.get("cefr_level", "B1"),
                    genre=st.session_state.get("genre", GENRES[0]),
                    task_prompt=st.session_state.get("task_prompt", ""),
                    feedback_language=st.session_state.get("feedback_language", FEEDBACK_LANGUAGES[0]),
                )
        except (EssayValidationError, LLMError, FeedbackEngineError) as exc:
            st.error(str(exc))
            return
        except Exception as exc:  # keep secrets and internals out of the learner-facing UI
            st.error(
                f"生成反馈时出现意外错误（{type(exc).__name__}）。请重试；若持续失败，"
                "可以切换到离线演示模式体验完整流程。"
            )
            return

    st.session_state.report = report
    st.session_state.unlocked = [1] * len(report.issues)
    st.session_state.attempt_text = ""
    st.session_state.reflection_note = ""
    st.session_state.workspace_tabs = TAB_LABELS[0]
    st.session_state.view = "results"
    st.rerun()


def _render_landing(choice: str, spec: ProviderSpec | None) -> None:
    st.markdown(ui.render_hero(), unsafe_allow_html=True)
    clicked = False
    with st.container(border=True, key="essay_composer"):
        if choice == MODE_DEMO:
            engine_note = "离线演示 · 已载入示例"
        else:
            assert spec is not None
            engine_note = f"{spec.display_name} 实时反馈 · 需 API Key"
        word_count = count_words(st.session_state.get("essay_text", ""))
        st.markdown(ui.render_composer_header(engine_note), unsafe_allow_html=True)
        sample_labels = [sample["short_label"] for sample in get_demo_samples()]
        st.pills(
            "内置示例",
            sample_labels,
            key="sample_picker",
            on_change=_on_pick_sample,
            label_visibility="collapsed",
        )
        if choice != MODE_DEMO:
            st.text_input(
                "作文标题（可选）",
                key="essay_title",
                max_chars=120,
                placeholder="给这一稿起个标题，或留空让 AI 拟一个中性短标题",
            )
        st.text_area(
            "英文作文原稿",
            key="essay_text",
            height=354,
            placeholder="Paste or write your English essay here…（30–1200 个英文单词）",
            label_visibility="collapsed",
        )
        foot_left, foot_right = st.columns([4.1, 1.42], vertical_alignment="center", gap="small")
        with foot_left:
            st.markdown(ui.render_composer_footer(word_count), unsafe_allow_html=True)
        with foot_right:
            clicked = st.button("开始诊断  →", key="analyze_button", type="primary", width="stretch")

    if clicked:
        _run_analysis(choice, spec)
    st.markdown(ui.render_principles(), unsafe_allow_html=True)


def _render_metrics_tab(report: FeedbackReport) -> None:
    st.markdown(ui.render_metrics_intro(), unsafe_allow_html=True)
    st.markdown(ui.render_metric_cards(report.metrics), unsafe_allow_html=True)
    left, right = st.columns([1.58, 1.0], gap="medium")
    with left:
        st.markdown(ui.render_rhythm_panel(report.metrics), unsafe_allow_html=True)
    with right:
        st.markdown(ui.render_reading_guide(report.metrics), unsafe_allow_html=True)


def _render_hints_tab(report: FeedbackReport) -> None:
    st.markdown(ui.render_hints_intro(), unsafe_allow_html=True)
    essay_col, hints_col = st.columns([0.86, 1.14], gap="medium")
    with essay_col:
        st.markdown(ui.render_annotated_essay(report), unsafe_allow_html=True)
    with hints_col:
        st.markdown(
            '<div class="hints-section-title">分级提示 · 点击按钮逐级解锁</div>',
            unsafe_allow_html=True,
        )
        for index, issue in enumerate(report.issues):
            unlocked = st.session_state.unlocked[index]
            with st.container(border=True, key=f"issue_card_{index}"):
                st.markdown(ui.render_issue_header(issue, index, unlocked), unsafe_allow_html=True)
                for level in range(unlocked):
                    st.markdown(ui.render_hint(level + 1, issue.hints[level]), unsafe_allow_html=True)
                st.markdown(ui.render_hint_footer(unlocked), unsafe_allow_html=True)
                if unlocked < 3:
                    label = (
                        "再给我一点提示 · 解锁 L2  →"
                        if unlocked == 1
                        else "还是卡住了？解锁 L3  →"
                    )
                    if st.button(label, key=f"unlock_{index}", type="secondary", width="stretch"):
                        st.session_state.unlocked[index] = unlocked + 1
                        st.rerun()
    st.markdown(ui.render_guard_footnote(report), unsafe_allow_html=True)


def _render_reflection_tab(report: FeedbackReport) -> None:
    if report.strengths:
        st.markdown(ui.render_strengths(report), unsafe_allow_html=True)
    reflect_col, notes_col = st.columns([1.24, 0.94], gap="large")
    with reflect_col:
        st.markdown(
            '<div class="reflection-intro">' + ui.render_reflection_intro() + "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(ui.render_reflection_cards(report), unsafe_allow_html=True)
    with notes_col:
        with st.container(border=True, key="notes_box"):
            st.markdown(ui.render_notes_header(), unsafe_allow_html=True)
            st.text_area(
                "我的修改尝试（任选一处）",
                key="attempt_text",
                height=128,
                placeholder="先抄下你选的原句，再写出自己修改后的版本，并说明为什么这样改……",
            )
            st.text_area(
                "我的反思笔记",
                key="reflection_note",
                height=128,
                placeholder="哪一级提示真正帮我看见了问题？下次写作文时，我准备怎样检查……",
            )
            markdown_record = report_to_markdown(
                report,
                note=st.session_state.get("reflection_note", ""),
                attempt=st.session_state.get("attempt_text", ""),
                unlocked=list(st.session_state.get("unlocked", [])),
            )
            st.download_button(
                "导出学习记录 · Markdown",
                data=markdown_record,
                file_name="socratic_feedback_record.md",
                mime="text/markdown",
                key="download_record",
                type="primary",
                width="stretch",
            )
            st.caption("记录只包含本次反馈、你解锁的层级和上述手写内容，不含 API Key。")
            st.markdown(
                '<div class="notes-next"><b>下一步：带着理由，再输出一稿</b>'
                "<p>按自己的理解修改一稿，再把新版本放回工作台。可以对比两次的语言档案，"
                "但请记住：指标只是透镜，真正重要的是你能否说出“为什么这样改”。</p></div>",
                unsafe_allow_html=True,
            )


def _render_results(report: FeedbackReport) -> None:
    if len(st.session_state.unlocked) != len(report.issues):
        st.session_state.unlocked = [1] * len(report.issues)
    head_left, head_right = st.columns([9.25, 1.22], vertical_alignment="top", gap="small")
    with head_left:
        st.markdown(ui.render_report_header(report), unsafe_allow_html=True)
    with head_right:
        if st.button("← 换一篇", key="back_button", type="secondary", width="stretch"):
            st.session_state.view = "input"
            st.rerun()
    tab_profile, tab_hints, tab_reflect = st.tabs(
        TAB_LABELS,
        key="workspace_tabs",
        on_change="rerun",
    )
    with tab_profile:
        _render_metrics_tab(report)
    with tab_hints:
        _render_hints_tab(report)
    with tab_reflect:
        _render_reflection_tab(report)


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="✎",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(APP_CSS, unsafe_allow_html=True)
    _init_state()
    choice, spec = _render_sidebar()
    report = st.session_state.get("report")
    if st.session_state.get("view") == "results" and isinstance(report, FeedbackReport):
        _render_results(report)
    else:
        _render_landing(choice, spec)


if __name__ == "__main__":
    main()
