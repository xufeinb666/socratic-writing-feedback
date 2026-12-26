"""Visual system for the Streamlit app: warm editorial paper meets forest ink."""

APP_CSS = r"""
<style>
:root {
  --ink: #17332D;
  --ink-soft: #36524B;
  --ink-muted: #6B7D75;
  --paper: #F5F0E5;
  --paper-deep: #EDE5D5;
  --surface: #FFFDF8;
  --surface-soft: #FBF7EE;
  --line: rgba(23, 51, 45, 0.12);
  --line-strong: rgba(23, 51, 45, 0.2);
  --coral: #C15B3D;
  --coral-dark: #9F432A;
  --coral-soft: #F8E8DD;
  --teal: #1F6B65;
  --teal-soft: #E4F0EC;
  --gold: #B9852D;
  --gold-soft: #FAF0D8;
  --sage: #7EA99B;
  --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Palatino, Georgia, "Songti SC", "STSong", "SimSun", serif;
  --serif-cn: "Source Han Serif SC", "Noto Serif SC", "Songti SC", "STZhongsong", "SimSun", Georgia, serif;
  --sans: "Aptos", "Segoe UI", "Microsoft YaHei", "PingFang SC", "Noto Sans SC", sans-serif;
  --shadow-card: 0 24px 55px -36px rgba(23, 51, 45, 0.38), 0 3px 14px -8px rgba(23, 51, 45, 0.12);
}

/* ---------- App shell ---------- */
html { scroll-behavior: smooth; }
.stApp {
  font-family: var(--sans);
  color: var(--ink);
  background:
    radial-gradient(52rem 28rem at 4% -6%, rgba(225, 160, 88, 0.16), transparent 62%),
    radial-gradient(44rem 30rem at 100% 0%, rgba(60, 138, 128, 0.13), transparent 64%),
    radial-gradient(38rem 28rem at 68% 108%, rgba(193, 91, 61, 0.07), transparent 66%),
    var(--paper);
}
[data-testid="stHeader"] { background: transparent; height: 0; min-height: 0; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; }
.block-container {
  max-width: 1280px !important;
  padding: 1.0rem 2.25rem 3.6rem 2.25rem !important;
}
::selection { background: rgba(193, 91, 61, 0.22); color: var(--ink); }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
  width: 302px !important;
  background:
    radial-gradient(18rem 16rem at 0% 0%, rgba(255, 253, 248, 0.6), transparent 75%),
    linear-gradient(180deg, #EFE8D8 0%, #F1EBDD 52%, #EAE1CF 100%) !important;
  border-right: 1px solid rgba(23, 51, 45, 0.11);
}
section[data-testid="stSidebar"] > div { width: 302px !important; }
[data-testid="stSidebarHeader"] { display: none; }
[data-testid="stSidebarContent"] { padding: 1.55rem 1.35rem 1.45rem 1.35rem; }
[data-testid="stSidebarCollapsedControl"] { display: none; }
.brand { display: flex; align-items: center; gap: 0.8rem; margin: 0 0 0.65rem; }
.brand-mark { width: 48px; height: 48px; flex: none; filter: drop-shadow(0 8px 12px rgba(23, 51, 45, 0.18)); }
.brand-mark svg { display: block; }
.brand-name { font-family: var(--serif); font-weight: 700; font-size: 1.72rem; line-height: 0.95; letter-spacing: -0.025em; color: var(--ink); }
.brand-sub { margin-top: 0.34rem; font-size: 0.62rem; line-height: 1; font-weight: 800; letter-spacing: 0.205em; text-transform: uppercase; color: var(--coral); }
.brand-tagline { margin: 0 0 0.9rem; font-size: 0.83rem; line-height: 1.72; color: var(--ink-soft); }
.side-label { display: flex; align-items: center; gap: 0.55rem; margin: 1.15rem 0 0.56rem; font-size: 0.66rem; font-weight: 800; letter-spacing: 0.16em; color: var(--ink-muted); text-transform: uppercase; }
.side-label::after { content: ""; height: 1px; flex: 1; background: linear-gradient(90deg, rgba(23, 51, 45, 0.16), transparent); }
[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 0.42rem; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  width: 100%;
  margin: 0;
  padding: 0.57rem 0.72rem;
  border: 1px solid rgba(23, 51, 45, 0.1);
  border-radius: 12px;
  background: rgba(255, 253, 248, 0.55);
  color: var(--ink-soft);
  transition: all 160ms ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255, 253, 248, 0.9); border-color: rgba(23, 51, 45, 0.2); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: var(--ink);
  border-color: var(--ink);
  color: #FFF9EF;
  box-shadow: 0 10px 20px -12px rgba(23, 51, 45, 0.55);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: #FFF9EF !important; font-weight: 650; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-size: 0.86rem; font-weight: 560; color: var(--ink-soft); }
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSidebar"] .stTextInput label p,
[data-testid="stSidebar"] .stSelectbox label p {
  font-size: 0.77rem; font-weight: 650; color: var(--ink-soft); margin-bottom: 0.25rem;
}
[data-testid="stSidebar"] .stTextInput [data-testid="stTextInputRootElement"],
[data-testid="stSidebar"] .stSelectbox .react-aria-ComboBox > div[role="group"] {
  background: rgba(255, 253, 248, 0.88) !important;
  border: 1px solid rgba(23, 51, 45, 0.14) !important;
  border-radius: 11px !important;
  min-height: 2.62rem;
  color: var(--ink);
  box-shadow: none !important;
  transition: border-color 140ms ease, box-shadow 140ms ease;
}
[data-testid="stSidebar"] .stTextInput [data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stSidebar"] .stSelectbox .react-aria-ComboBox > div[role="group"]:focus-within {
  border-color: var(--coral) !important;
  box-shadow: 0 0 0 3px rgba(193, 91, 61, 0.11) !important;
}
[data-testid="stSidebar"] .stTextInput input { background: transparent !important; color: var(--ink) !important; font-size: 0.81rem; padding: 0.48rem 0.68rem; }
[data-testid="stSidebar"] .stTextInput input::placeholder { color: rgba(54, 82, 75, 0.52); }
[data-testid="stSidebar"] .stSelectbox .react-aria-ComboBox input { font-size: 0.83rem; color: var(--ink) !important; padding-left: 0.68rem; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { font-size: 0.73rem; line-height: 1.55; color: var(--ink-muted); }
[data-testid="stSidebar"] [data-testid="stExpander"] { border: 1px dashed rgba(23, 51, 45, 0.18); border-radius: 12px; background: rgba(255, 253, 248, 0.3); margin-top: 0.4rem; }
[data-testid="stSidebar"] [data-testid="stExpander"] summary { padding: 0.48rem 0.7rem; font-size: 0.8rem; font-weight: 600; color: var(--ink-soft); }
[data-testid="stSidebar"] [data-testid="stExpander"] summary p { font-size: 0.8rem; }
[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding: 0.25rem 0.7rem 0.7rem; }
.side-mode-note { margin: 0.15rem 0 0.7rem; padding: 0.62rem 0.72rem; border-radius: 11px; background: rgba(255, 253, 248, 0.48); border: 1px solid rgba(23, 51, 45, 0.08); font-size: 0.76rem; line-height: 1.58; color: var(--ink-soft); }
.side-mode-note b { color: var(--ink); font-weight: 700; }
.privacy-card { margin-top: 0.95rem; padding: 0.88rem 0.9rem 0.8rem; border-radius: 14px; background: rgba(23, 51, 45, 0.055); border: 1px solid rgba(23, 51, 45, 0.09); }
.privacy-title { display: flex; align-items: center; gap: 0.42rem; font-size: 0.78rem; font-weight: 750; color: var(--ink); margin-bottom: 0.35rem; }
.privacy-title svg { color: var(--teal); }
.privacy-card p { margin: 0 0 0.45rem; font-size: 0.74rem; line-height: 1.67; color: var(--ink-soft); }
.privacy-small { font-size: 0.69rem; line-height: 1.55; color: var(--ink-muted); }
.dot-ok { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: var(--teal); margin-right: 0.35rem; vertical-align: 0.08em; }
.side-version { margin-top: 0.9rem; padding-top: 0.75rem; border-top: 1px solid rgba(23, 51, 45, 0.11); font-size: 0.61rem; line-height: 1.75; letter-spacing: 0.09em; color: rgba(54, 82, 75, 0.63); }

/* ---------- Shared typographic atoms ---------- */
.eyebrow, .section-kicker { font-family: var(--sans); font-size: 0.67rem; font-weight: 800; letter-spacing: 0.17em; text-transform: uppercase; color: var(--coral); }
.eyebrow { display: flex; align-items: center; gap: 0.62rem; }
.eyebrow-mark { display: inline-block; width: 26px; height: 2px; border-radius: 2px; background: var(--coral); }
.section-kicker { display: block; line-height: 1.55; }

/* ---------- Hero ---------- */
.hero { display: flex; align-items: center; justify-content: space-between; gap: 2.2rem; padding: 0.24rem 0 1.04rem; }
.hero-copy { flex: 1 1 auto; min-width: 0; }
.hero h1 { font-family: var(--serif-cn); font-weight: 700; font-size: clamp(2.5rem, 4.08vw, 3.82rem); line-height: 1.2; letter-spacing: 0.005em; color: var(--ink); margin: 0.62rem 0 0.8rem; }
.hero-accent { position: relative; color: var(--coral); display: inline-block; isolation: isolate; }
.hero-accent::after { content: ""; position: absolute; z-index: -1; left: 3%; right: -3%; bottom: 0.04em; height: 0.22em; border-radius: 999px; background: linear-gradient(90deg, rgba(231, 169, 76, 0.62), rgba(193, 91, 61, 0.32)); transform: rotate(-1.1deg); }
.hero-lead { max-width: 38rem; margin: 0 0 0.9rem; color: var(--ink-soft); font-size: 0.985rem; line-height: 1.8; letter-spacing: 0.005em; }
.hero-lead strong { color: var(--ink); font-weight: 700; }
.theory-chips { display: flex; flex-wrap: wrap; gap: 0.48rem; }
.theory-chip { display: inline-flex; align-items: center; gap: 0.42rem; padding: 0.36rem 0.74rem; border-radius: 999px; border: 1px solid rgba(23, 51, 45, 0.1); background: rgba(255, 253, 248, 0.62); color: var(--ink-soft); font-size: 0.75rem; font-weight: 600; white-space: nowrap; }
.theory-chip::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: var(--sage); }
.chip-a::before { background: var(--coral); }
.chip-b::before { background: var(--teal); }
.chip-c::before { background: var(--gold); }
.hero-art { flex: 0 0 336px; position: relative; padding: 0.55rem 0.45rem 1.1rem 0; }
.ladder-card { position: relative; overflow: hidden; padding: 1.28rem 1.38rem 1.12rem; border-radius: 24px; color: #FFF9EF; background: linear-gradient(155deg, #1D3D35 0%, #17332D 55%, #132B26 100%); box-shadow: 0 30px 55px -30px rgba(23, 51, 45, 0.72), inset 0 1px 0 rgba(255, 255, 255, 0.09); transform: rotate(1.3deg); }
.ladder-card::before { content: ""; position: absolute; width: 190px; height: 190px; right: -78px; top: -88px; border-radius: 50%; background: radial-gradient(circle, rgba(231, 169, 76, 0.24), transparent 68%); pointer-events: none; }
.ladder-card::after { content: ""; position: absolute; width: 130px; height: 130px; left: -70px; bottom: -75px; border-radius: 50%; border: 1px solid rgba(255, 249, 239, 0.09); }
.ladder-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.45rem; font-size: 0.6rem; font-weight: 750; letter-spacing: 0.2em; color: rgba(245, 217, 162, 0.88); position: relative; z-index: 1; }
.ladder-dots { color: rgba(255, 249, 239, 0.36); letter-spacing: 0.12em; font-size: 0.85rem; }
.rung { display: flex; align-items: center; gap: 0.78rem; padding: 0.42rem 0; position: relative; z-index: 1; }
.rung-badge { flex: none; width: 41px; height: 41px; border-radius: 13px; display: grid; place-items: center; color: #17332D; font-family: var(--serif); font-size: 0.86rem; font-weight: 800; letter-spacing: 0.02em; }
.rung-1 .rung-badge { background: #F3D99F; }
.rung-2 .rung-badge { background: #A8D3C4; }
.rung-3 .rung-badge { background: #F0B39B; }
.rung b { display: block; font-family: var(--serif); font-size: 1.08rem; line-height: 1.15; font-weight: 700; color: #FFF9EF; letter-spacing: 0.005em; }
.rung small { display: block; margin-top: 0.14rem; font-family: Georgia, var(--serif); font-size: 0.73rem; line-height: 1.35; color: rgba(255, 249, 239, 0.62); font-style: italic; }
.rung-line { height: 1px; margin-left: 3.27rem; background: linear-gradient(90deg, rgba(255, 249, 239, 0.18), transparent); }
.answer-lock { display: flex; align-items: center; gap: 0.5rem; margin-top: 0.52rem; padding-top: 0.78rem; border-top: 1px dashed rgba(255, 249, 239, 0.22); font-family: Georgia, var(--serif); font-style: italic; font-size: 0.96rem; color: #F3D99F; position: relative; z-index: 1; }
.lock-icon { display: inline-flex; }
.art-seal { position: absolute; right: -8px; bottom: -6px; width: 91px; height: 91px; border-radius: 50%; background: linear-gradient(145deg, #D57251, #B74E31); color: #FFF9EF; display: flex; flex-direction: column; align-items: center; justify-content: center; transform: rotate(-8deg); box-shadow: 0 14px 24px -12px rgba(159, 67, 42, 0.7), inset 0 0 0 2px rgba(255, 249, 239, 0.22); }
.art-seal span { font-size: 0.52rem; font-weight: 800; letter-spacing: 0.22em; opacity: 0.84; margin-bottom: 0.12rem; }
.art-seal b { font-family: var(--serif-cn); font-size: 1.12rem; line-height: 1.24; font-weight: 700; text-align: center; }

/* ---------- Streamlit inputs, buttons and containers ---------- */
.stTextInput [data-testid="stTextInputRootElement"] {
  background: var(--surface) !important;
  border: 1px solid rgba(23, 51, 45, 0.14) !important;
  border-radius: 13px !important;
  box-shadow: none !important;
  transition: border-color 150ms ease, box-shadow 150ms ease;
}
.stTextInput [data-testid="stTextInputRootElement"]:focus-within {
  border-color: var(--coral) !important;
  box-shadow: 0 0 0 3px rgba(193, 91, 61, 0.1) !important;
}
.stTextInput input { background: transparent !important; color: var(--ink) !important; font-family: var(--sans) !important; font-size: 0.87rem; padding: 0.55rem 0.78rem; }
.stTextInput input::placeholder { color: rgba(54, 82, 75, 0.46); }
.stSelectbox .react-aria-ComboBox > div[role="group"] {
  background: var(--surface) !important;
  border: 1px solid rgba(23, 51, 45, 0.14) !important;
  border-radius: 13px !important;
  box-shadow: none !important;
}
.stTextArea textarea {
  font-family: Georgia, "Times New Roman", "Songti SC", "SimSun", serif !important;
  font-size: 0.995rem !important;
  line-height: 1.8 !important;
  letter-spacing: 0.003em;
  color: var(--ink) !important;
  background: var(--surface) !important;
  border: 1px solid rgba(23, 51, 45, 0.13) !important;
  border-radius: 15px !important;
  padding: 0.9rem 1.08rem !important;
  box-shadow: inset 0 1px 3px rgba(23, 51, 45, 0.035) !important;
  caret-color: var(--coral);
  transition: border-color 150ms ease, box-shadow 150ms ease;
}
.stTextArea textarea:focus { border-color: var(--coral) !important; box-shadow: 0 0 0 3px rgba(193, 91, 61, 0.1), inset 0 1px 3px rgba(23, 51, 45, 0.03) !important; outline: none !important; }
.stTextArea textarea::placeholder { color: rgba(54, 82, 75, 0.43) !important; font-style: italic; }
.stTextArea [data-baseweb="textarea"] { border: none !important; background: transparent !important; }
.stTextArea > label p, .stTextInput > label p { font-family: var(--sans); font-size: 0.77rem; font-weight: 700; letter-spacing: 0.02em; color: var(--ink-soft); }
.stButton button, .stDownloadButton button {
  font-family: var(--sans) !important;
  font-weight: 700 !important;
  letter-spacing: 0.015em;
  border-radius: 999px !important;
  min-height: 2.76rem;
  padding: 0.56rem 1.28rem !important;
  transition: transform 150ms ease, box-shadow 150ms ease, background 150ms ease, color 150ms ease, border-color 150ms ease !important;
}
.stButton button:focus-visible, .stDownloadButton button:focus-visible { outline: 2px solid var(--coral) !important; outline-offset: 2px; }
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"] {
  background: linear-gradient(135deg, #CB6445 0%, #B44B2F 100%) !important;
  color: #FFF9EF !important;
  border: 1px solid rgba(159, 67, 42, 0.45) !important;
  box-shadow: 0 13px 24px -13px rgba(159, 67, 42, 0.66), inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
}
.stButton button[kind="primary"]:hover, .stDownloadButton button[kind="primary"]:hover {
  background: linear-gradient(135deg, #D16B4C 0%, #B84C2F 100%) !important;
  transform: translateY(-1px);
  box-shadow: 0 18px 28px -14px rgba(159, 67, 42, 0.72) !important;
}
.stButton button[kind="secondary"] {
  background: rgba(255, 253, 248, 0.82) !important;
  color: var(--ink) !important;
  border: 1px solid rgba(23, 51, 45, 0.17) !important;
  box-shadow: 0 6px 12px -10px rgba(23, 51, 45, 0.3) !important;
}
.stButton button[kind="secondary"]:hover { background: var(--surface) !important; border-color: var(--coral) !important; color: var(--coral-dark) !important; transform: translateY(-1px); }
.stDownloadButton button[kind="primary"] { background: linear-gradient(135deg, #1E3F36, #17332D) !important; border-color: var(--ink) !important; box-shadow: 0 13px 24px -13px rgba(23, 51, 45, 0.62) !important; }
.stDownloadButton button[kind="primary"]:hover { background: linear-gradient(135deg, #23483E, #17332D) !important; }

/* Native bordered containers are styled by key where possible, with a graceful fallback. */
[data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-essay_composer),
[data-testid="stVerticalBlockBorderWrapper"].st-key-essay_composer,
.st-key-essay_composer[data-testid="stVerticalBlockBorderWrapper"] {
  background: linear-gradient(160deg, rgba(255, 253, 248, 0.98), rgba(252, 248, 239, 0.96)) !important;
  border: 1px solid rgba(23, 51, 45, 0.11) !important;
  border-radius: 26px !important;
  padding: 1.3rem 1.5rem 1.22rem !important;
  box-shadow: var(--shadow-card);
}
.composer-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; margin: 0 0 0.32rem; }
.composer-head h2 { margin: 0.28rem 0 0; font-family: var(--serif-cn); font-weight: 700; font-size: 1.52rem; line-height: 1.35; color: var(--ink); letter-spacing: 0.008em; }
.composer-status { flex: none; display: inline-flex; align-items: center; gap: 0.43rem; margin-top: 0.16rem; padding: 0.3rem 0.68rem; border-radius: 999px; border: 1px solid rgba(31, 107, 101, 0.16); background: rgba(31, 107, 101, 0.065); color: var(--teal); font-size: 0.71rem; font-weight: 700; white-space: nowrap; }
.status-dot { width: 6px; height: 6px; border-radius: 50%; background: #2F9C85; box-shadow: 0 0 0 3px rgba(47, 156, 133, 0.12); }
.st-key-essay_composer [data-testid="stButtonGroup"] { margin-top: 0.1rem; }
.st-key-essay_composer [data-testid="stButtonGroup"] > label { display: none; }
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"] {
  border-radius: 999px !important;
  border: 1px solid rgba(23, 51, 45, 0.13) !important;
  background: rgba(255, 255, 255, 0.68) !important;
  color: var(--ink-soft) !important;
  font-family: var(--sans) !important;
  font-size: 0.76rem !important;
  font-weight: 650 !important;
  padding: 0.32rem 0.82rem !important;
  min-height: 2rem !important;
  box-shadow: none !important;
}
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"] p { font-size: inherit !important; font-weight: inherit !important; color: inherit !important; }
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"] span { color: inherit !important; }
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"]:hover { border-color: var(--coral) !important; color: var(--coral-dark) !important; }
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"][aria-checked="true"],
.st-key-essay_composer [data-testid="stButtonGroup"] button[data-variant="pills"][data-selected="true"] {
  background: var(--ink) !important;
  color: #FFF9EF !important;
  border-color: var(--ink) !important;
  box-shadow: 0 7px 15px -10px rgba(23, 51, 45, 0.6) !important;
}
.composer-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 0.52rem; font-size: 0.77rem; color: var(--ink-muted); padding-top: 0.08rem; }
.meta-strong { color: var(--ink); font-weight: 700; }
.meta-divider { width: 3px; height: 3px; border-radius: 50%; background: rgba(23, 51, 45, 0.32); }
.st-key-essay_composer .stButton { margin-top: 0.1rem; }
.st-key-essay_composer .stButton button { min-height: 2.95rem; font-size: 0.93rem; padding-left: 1.55rem !important; padding-right: 1.55rem !important; }
.composer-title-label { margin-top: 0.22rem; }

/* ---------- Principles ---------- */
.principles { padding-top: 1.65rem; }
.principles-head { display: flex; align-items: baseline; gap: 0.9rem; margin-bottom: 0.82rem; }
.principles-head h2 { margin: 0; font-family: var(--serif-cn); font-weight: 700; font-size: 1.34rem; color: var(--ink); letter-spacing: 0.01em; }
.principle-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.92rem; }
.principle-card { position: relative; overflow: hidden; padding: 1.04rem 1.08rem 0.92rem; border-radius: 18px; background: rgba(255, 253, 248, 0.65); border: 1px solid rgba(23, 51, 45, 0.095); box-shadow: 0 16px 30px -27px rgba(23, 51, 45, 0.4); }
.principle-card::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--accent); opacity: 0.86; }
.p-coral { --accent: var(--coral); --accent-soft: var(--coral-soft); }
.p-teal { --accent: var(--teal); --accent-soft: var(--teal-soft); }
.p-gold { --accent: var(--gold); --accent-soft: var(--gold-soft); }
.principle-top { display: flex; align-items: center; justify-content: space-between; }
.principle-num { font-family: Georgia, var(--serif); font-style: italic; font-size: 0.88rem; color: var(--accent); font-weight: 700; }
.principle-arrow { color: var(--accent); opacity: 0.65; display: inline-flex; transform: rotate(-35deg); }
.principle-title { display: flex; align-items: baseline; flex-wrap: wrap; gap: 0.48rem; margin-top: 0.32rem; }
.principle-title h3 { margin: 0; font-family: var(--serif-cn); font-size: 1.12rem; font-weight: 700; color: var(--ink); }
.principle-title span { font-size: 0.55rem; font-weight: 800; letter-spacing: 0.14em; color: var(--accent); }
.principle-card p { margin: 0.36rem 0 0.6rem; font-size: 0.79rem; line-height: 1.73; color: var(--ink-soft); }
.principle-theory { display: inline-block; padding: 0.18rem 0.54rem; border-radius: 999px; background: var(--accent-soft); color: var(--accent); font-size: 0.65rem; font-weight: 700; letter-spacing: 0.015em; }

/* ---------- Report header ---------- */
.report-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 1.3rem; padding: 0.4rem 0 0.7rem; }
.report-title { min-width: 0; }
.report-title h1 { margin: 0.46rem 0 0.66rem; font-family: var(--serif); font-weight: 700; font-size: clamp(1.62rem, 2.25vw, 2.12rem); line-height: 1.2; letter-spacing: -0.014em; color: var(--ink); }
.meta-row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.58rem; color: var(--ink-soft); font-size: 0.78rem; }
.meta-pill { display: inline-block; padding: 0.22rem 0.64rem; border-radius: 999px; font-weight: 700; font-size: 0.7rem; letter-spacing: 0.02em; }
.pill-level { color: var(--coral-dark); background: rgba(193, 91, 61, 0.105); border: 1px solid rgba(193, 91, 61, 0.15); }
.meta-plain { font-weight: 560; }
.meta-dot { width: 3px; height: 3px; border-radius: 50%; background: rgba(23, 51, 45, 0.35); }
.guard-card { flex: none; display: flex; align-items: center; gap: 0.65rem; padding: 0.65rem 0.88rem; margin-top: 0.3rem; border-radius: 15px; background: rgba(255, 253, 248, 0.7); border: 1px solid rgba(31, 107, 101, 0.15); box-shadow: 0 10px 20px -18px rgba(23, 51, 45, 0.4); }
.guard-icon { width: 34px; height: 34px; border-radius: 11px; background: var(--teal-soft); color: var(--teal); display: grid; place-items: center; flex: none; }
.guard-card b { display: block; font-size: 0.77rem; font-weight: 750; color: var(--ink); line-height: 1.35; }
.guard-card small { display: block; margin-top: 0.08rem; font-size: 0.68rem; color: var(--ink-muted); white-space: nowrap; }
.guard-fixed { border-color: rgba(185, 133, 45, 0.28); }
.guard-fixed .guard-icon { background: var(--gold-soft); color: var(--gold); }
.st-key-back_button { margin-top: 0.34rem; }
.st-key-back_button button { min-height: 2.35rem !important; font-size: 0.78rem !important; padding: 0.38rem 0.9rem !important; color: var(--ink-soft) !important; }

/* ---------- Tabs ---------- */
.st-key-workspace_tabs [role="tablist"] {
  gap: 0.22rem;
  width: fit-content;
  padding: 0.32rem;
  margin: 0.38rem 0 1.05rem;
  border-radius: 999px;
  background: rgba(23, 51, 45, 0.065);
  border: 1px solid rgba(23, 51, 45, 0.06);
}
.st-key-workspace_tabs [role="tab"] {
  position: relative;
  height: auto;
  padding: 0.54rem 1.05rem;
  border-radius: 999px;
  background: transparent;
  color: var(--ink-soft);
  font-family: var(--sans);
  font-size: 0.84rem;
  font-weight: 650;
  letter-spacing: 0.015em;
  transition: all 160ms ease;
}
.st-key-workspace_tabs [role="tab"] p { font-size: 0.84rem; font-weight: inherit; color: inherit !important; }
.st-key-workspace_tabs [role="tab"]:hover { color: var(--ink); background: rgba(255, 253, 248, 0.52); }
.st-key-workspace_tabs [role="tab"][aria-selected="true"] { background: var(--ink) !important; color: #FFF9EF !important; box-shadow: 0 8px 15px -10px rgba(23, 51, 45, 0.54); }
.st-key-workspace_tabs [role="tab"][aria-selected="true"] p { color: #FFF9EF !important; }
.st-key-workspace_tabs [role="tab"] .react-aria-SelectionIndicator { display: none !important; }
.st-key-workspace_tabs [role="tablist"]::after, .st-key-workspace_tabs [role="tablist"]::before { display: none !important; }
.st-key-workspace_tabs [role="tabpanel"] { padding-top: 0.08rem; }

/* ---------- Section intros ---------- */
.section-intro { display: flex; align-items: flex-end; justify-content: space-between; gap: 1rem; margin: 0.25rem 0 0.95rem; }
.section-intro h2 { margin: 0.27rem 0 0; font-family: var(--serif-cn); font-size: 1.68rem; font-weight: 700; line-height: 1.38; letter-spacing: 0.008em; color: var(--ink); }
.intro-copy { margin: 0.45rem 0 0; max-width: 35rem; font-size: 0.88rem; line-height: 1.8; color: var(--ink-soft); }
.local-badge { flex: none; display: inline-flex; align-items: center; gap: 0.45rem; padding: 0.38rem 0.74rem; margin-bottom: 0.16rem; border-radius: 999px; background: rgba(255, 253, 248, 0.68); border: 1px solid var(--line); color: var(--ink-soft); font-size: 0.71rem; font-weight: 600; white-space: nowrap; }
.local-dot { width: 6px; height: 6px; border-radius: 50%; background: #2F9C85; }

/* ---------- Metrics ---------- */
.metric-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.9rem; margin-bottom: 0.95rem; }
.metric-card { position: relative; overflow: hidden; padding: 1.02rem 1.02rem 0.9rem; border-radius: 19px; background: rgba(255, 253, 248, 0.86); border: 1px solid rgba(23, 51, 45, 0.1); box-shadow: 0 19px 34px -29px rgba(23, 51, 45, 0.42); min-height: 220px; display: flex; flex-direction: column; }
.metric-card::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: var(--tone); }
.metric-card::after { content: ""; position: absolute; right: -32px; top: -38px; width: 115px; height: 115px; border-radius: 50%; background: var(--tone-bg); opacity: 0.7; pointer-events: none; }
.tone-ink { --tone: var(--ink); --tone-bg: rgba(23, 51, 45, 0.075); }
.tone-coral { --tone: var(--coral); --tone-bg: rgba(193, 91, 61, 0.095); }
.tone-teal { --tone: var(--teal); --tone-bg: rgba(31, 107, 101, 0.1); }
.tone-gold { --tone: var(--gold); --tone-bg: rgba(185, 133, 45, 0.12); }
.metric-head { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; position: relative; z-index: 1; }
.metric-icon { width: 34px; height: 34px; display: grid; place-items: center; border-radius: 11px; background: var(--tone-bg); color: var(--tone); }
.metric-index { font-size: 0.53rem; font-weight: 800; letter-spacing: 0.105em; color: var(--ink-muted); text-align: right; line-height: 1.4; max-width: 9.5rem; }
.metric-label { margin-top: 0.65rem; font-size: 0.86rem; font-weight: 750; color: var(--ink); letter-spacing: 0.02em; }
.metric-value { display: flex; align-items: baseline; gap: 0.38rem; margin-top: 0.04rem; font-family: Georgia, var(--serif); font-weight: 700; font-size: 2.45rem; line-height: 1.15; letter-spacing: -0.035em; color: var(--ink); white-space: nowrap; }
.metric-unit { font-family: var(--sans); font-size: 0.69rem; font-weight: 700; letter-spacing: 0.035em; color: var(--tone); }
.metric-chips { display: flex; flex-wrap: wrap; gap: 0.34rem; margin-top: 0.2rem; }
.metric-chips > span { display: inline-block; padding: 0.2rem 0.48rem; border-radius: 7px; background: rgba(23, 51, 45, 0.047); color: var(--ink-soft); font-size: 0.68rem; font-weight: 600; line-height: 1.5; white-space: nowrap; }
.metric-chips > span.band-chip { background: var(--tone-bg); color: var(--tone); font-weight: 750; }
.metric-note { margin: auto 0 0; padding-top: 0.62rem; font-size: 0.68rem; line-height: 1.56; color: var(--ink-muted); }
.panel { border-radius: 20px; background: rgba(255, 253, 248, 0.82); border: 1px solid rgba(23, 51, 45, 0.1); box-shadow: 0 20px 38px -32px rgba(23, 51, 45, 0.4); padding: 1.1rem 1.17rem 1.02rem; }
.panel h3 { margin: 0.22rem 0 0; font-family: var(--serif-cn); font-size: 1.27rem; font-weight: 700; color: var(--ink); }
.rhythm-panel { margin-bottom: 0.95rem; }
.panel-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; }
.chart-legend { display: flex; gap: 0.85rem; align-items: center; padding-top: 0.3rem; font-size: 0.69rem; font-weight: 600; color: var(--ink-muted); }
.chart-legend span { display: inline-flex; align-items: center; gap: 0.32rem; white-space: nowrap; }
.legend-dot { width: 8px; height: 8px; border-radius: 3px; display: inline-block; }
.legend-dot.normal { background: linear-gradient(180deg, #66A99A, #2E7D76); }
.legend-dot.long { background: linear-gradient(180deg, #E39578, #C15B3D); }
.legend-dash { display: inline-block; width: 16px; height: 0; border-top: 1px dashed rgba(193, 91, 61, 0.8); }
.rhythm-chart { margin-top: 0.68rem; }
.rhythm-plot { position: relative; height: 162px; display: flex; align-items: flex-end; gap: 0.22rem; padding: 12px 0.38rem 0; border-bottom: 1px solid rgba(23, 51, 45, 0.15); background: repeating-linear-gradient(to top, transparent 0, transparent 39px, rgba(23, 51, 45, 0.035) 40px); }
.ref-line { position: absolute; left: 0; right: 0; bottom: var(--ref); border-top: 1px dashed rgba(193, 91, 61, 0.65); z-index: 1; pointer-events: none; }
.bar-col { position: relative; flex: 1; height: 100%; min-width: 0; }
.bar { position: absolute; bottom: 0; left: 50%; transform: translateX(-50%); width: min(24px, 68%); height: var(--h); min-height: 4px; border-radius: 6px 6px 2px 2px; z-index: 2; transition: filter 150ms ease; }
.bar.normal { background: linear-gradient(180deg, #75B4A4 0%, #3A8A80 60%, #25716B 100%); }
.bar.long { background: linear-gradient(180deg, #E9A181 0%, #D77556 55%, #C15B3D 100%); box-shadow: 0 5px 12px -8px rgba(193, 91, 61, 0.8); }
.bar-col:hover .bar { filter: brightness(1.07) saturate(1.08); }
.bar-val { position: absolute; left: 50%; bottom: calc(var(--h) + 5px); transform: translateX(-50%); z-index: 3; font-family: var(--sans); font-size: 0.63rem; font-weight: 650; color: var(--ink-soft); line-height: 1; }
.bar-col:hover .bar-val { color: var(--coral-dark); font-weight: 800; }
.rhythm-axis { display: flex; gap: 0.22rem; padding: 0.32rem 0.38rem 0; }
.rhythm-axis span { flex: 1; text-align: center; font-family: var(--sans); font-size: 0.61rem; color: var(--ink-muted); }
.rhythm-foot { display: flex; align-items: center; flex-wrap: wrap; gap: 0.38rem; margin-top: 0.66rem; }
.rhythm-foot-label { margin-right: 0.22rem; font-size: 0.7rem; font-weight: 750; letter-spacing: 0.05em; color: var(--ink-muted); }
.rhythm-tag { display: inline-block; padding: 0.18rem 0.58rem; border-radius: 999px; background: rgba(31, 107, 101, 0.075); color: var(--teal); font-size: 0.7rem; font-weight: 650; }
.guide-panel { background: linear-gradient(160deg, rgba(255, 253, 248, 0.86), rgba(246, 239, 224, 0.84)); }
.guide-list { display: grid; gap: 0.48rem; margin-top: 0.58rem; }
.guide-item { display: flex; gap: 0.64rem; align-items: flex-start; }
.guide-num { flex: none; width: 21px; height: 21px; border-radius: 50%; background: rgba(23, 51, 45, 0.08); color: var(--ink); display: grid; place-items: center; font-family: Georgia, var(--serif); font-size: 0.69rem; font-weight: 700; margin-top: 0.06rem; }
.guide-item b { display: block; font-family: var(--sans); font-size: 0.79rem; font-weight: 750; color: var(--ink); line-height: 1.55; }
.guide-item p { margin: 0.07rem 0 0; font-size: 0.76rem; line-height: 1.68; color: var(--ink-soft); }
.guide-summary { margin-top: 0.72rem; padding: 0.66rem 0.78rem; border-radius: 12px; background: rgba(255, 253, 248, 0.8); border: 1px solid rgba(23, 51, 45, 0.085); }
.guide-summary-title { display: block; margin-bottom: 0.2rem; font-size: 0.68rem; font-weight: 800; letter-spacing: 0.08em; color: var(--coral-dark); }
.guide-summary p { margin: 0; font-size: 0.77rem; line-height: 1.78; color: var(--ink-soft); }

/* ---------- Hint workspace ---------- */
.hints-intro { margin-bottom: 0.85rem; }
.hints-section-title { margin: 0 0 0.6rem; font-family: var(--sans); font-size: 0.72rem; font-weight: 800; letter-spacing: 0.12em; color: var(--ink-muted); }
.essay-paper { background: linear-gradient(170deg, #FFFEFB, #FCF8EF); border: 1px solid rgba(23, 51, 45, 0.11); border-radius: 21px; padding: 1.22rem 1.26rem 1.05rem; box-shadow: var(--shadow-card); position: relative; overflow: hidden; }
.essay-paper::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: linear-gradient(180deg, var(--gold), rgba(185, 133, 45, 0.25)); }
.paper-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.6rem; padding-bottom: 0.78rem; margin-bottom: 0.82rem; border-bottom: 1px solid rgba(23, 51, 45, 0.085); }
.paper-head h3 { margin: 0.19rem 0 0; font-family: var(--serif-cn); font-size: 1.26rem; font-weight: 700; color: var(--ink); }
.paper-tag { flex: none; display: inline-block; margin-top: 0.12rem; padding: 0.24rem 0.56rem; border-radius: 999px; background: rgba(185, 133, 45, 0.1); color: #8B641F; font-size: 0.66rem; font-weight: 700; white-space: nowrap; }
.paper-body { font-family: Georgia, "Times New Roman", "Songti SC", serif; font-size: 1.02rem; line-height: 1.92; color: #243B35; letter-spacing: 0.004em; }
.paper-body p { margin: 0 0 0.78rem; }
.paper-body p:last-child { margin-bottom: 0.2rem; }
.notice-mark { color: inherit; padding: 0.08em 0.18em 0.1em; border-radius: 5px; background: var(--mark-bg); box-shadow: inset 0 -2px 0 var(--mark-line); box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.mark-0 { --mark-bg: rgba(232, 147, 115, 0.22); --mark-line: rgba(193, 91, 61, 0.55); }
.mark-1 { --mark-bg: rgba(104, 186, 174, 0.22); --mark-line: rgba(31, 107, 101, 0.5); }
.mark-2 { --mark-bg: rgba(232, 190, 100, 0.28); --mark-line: rgba(185, 133, 45, 0.55); }
.mark-3 { --mark-bg: rgba(129, 166, 197, 0.23); --mark-line: rgba(66, 123, 159, 0.5); }
.mark-index { display: inline-grid; place-items: center; width: 1.13em; height: 1.13em; margin-left: 0.15em; border-radius: 50%; background: #17332D; color: #FFF9EF !important; font-family: var(--sans); font-size: 0.57em; font-weight: 800; line-height: 1; vertical-align: super; letter-spacing: 0; }
.mark-0 .mark-index { background: #B95134; }
.mark-1 .mark-index { background: #1F6B65; }
.mark-2 .mark-index { background: #9C6D1F; }
.mark-3 .mark-index { background: #3D7392; }
.paper-foot { display: flex; align-items: flex-start; gap: 0.45rem; margin-top: 0.95rem; padding-top: 0.68rem; border-top: 1px dashed rgba(23, 51, 45, 0.15); font-size: 0.73rem; line-height: 1.65; color: var(--ink-muted); }
.paper-foot-mark { flex: none; width: 8px; height: 8px; border-radius: 50%; background: linear-gradient(135deg, var(--coral), var(--gold)); margin-top: 0.32rem; }
[class*="st-key-issue_card_"] { background: linear-gradient(155deg, rgba(255, 253, 248, 0.97), rgba(253, 249, 241, 0.96)) !important; border: 1px solid rgba(23, 51, 45, 0.105) !important; border-radius: 21px !important; padding: 1.08rem 1.12rem 1.02rem !important; box-shadow: 0 20px 38px -32px rgba(23, 51, 45, 0.4) !important; margin-bottom: 0.86rem; }
.issue-head { display: flex; align-items: center; gap: 0.72rem; }
.issue-number { flex: none; width: 37px; height: 37px; border-radius: 12px; background: var(--ink); color: #F3D99F; display: grid; place-items: center; font-family: Georgia, var(--serif); font-size: 0.86rem; font-weight: 700; letter-spacing: 0.01em; }
.issue-title { flex: 1; min-width: 0; }
.issue-title .section-kicker { font-size: 0.56rem; letter-spacing: 0.136em; color: var(--ink-muted); }
.issue-title h3 { margin: 0.1rem 0 0; font-family: var(--serif-cn); font-size: 1.18rem; line-height: 1.35; font-weight: 700; color: var(--ink); }
.level-meter { flex: none; display: inline-flex; gap: 3px; align-items: center; padding: 3px; border-radius: 999px; background: rgba(23, 51, 45, 0.055); }
.meter-pill { display: inline-block; padding: 0.17rem 0.38rem; border-radius: 999px; font-size: 0.58rem; font-weight: 750; letter-spacing: 0.01em; line-height: 1.35; }
.meter-pill.on { background: var(--ink); color: #FFF9EF; }
.meter-pill.off { color: rgba(54, 82, 75, 0.39); }
.issue-excerpt { margin: 0.74rem 0 0.6rem; padding: 0.57rem 0.78rem; border-radius: 11px; border-left: 3px solid var(--coral); background: rgba(193, 91, 61, 0.062); color: #253F38; font-family: Georgia, "Times New Roman", serif; font-size: 0.96rem; font-style: italic; line-height: 1.6; }
.excerpt-quote { color: rgba(193, 91, 61, 0.56); font-family: Georgia, serif; font-size: 1.14rem; font-style: normal; }
.issue-why { margin: 0 0 0.75rem; font-size: 0.83rem; line-height: 1.8; color: var(--ink-soft); }
.why-label { display: inline-block; margin-right: 0.48rem; padding: 0.12rem 0.4rem; border-radius: 5px; background: rgba(23, 51, 45, 0.07); font-size: 0.65rem; font-weight: 750; color: var(--ink-soft); vertical-align: 0.08em; white-space: nowrap; }
.hint { position: relative; margin-top: 0.55rem; padding: 0.64rem 0.78rem 0.68rem 0.86rem; border-radius: 13px; border: 1px solid var(--hint-line); background: var(--hint-bg); animation: rungIn 300ms ease both; }
.rung-1 { --hint-bg: #F3F8F4; --hint-line: rgba(60, 132, 109, 0.21); --hint-ink: #226A58; --hint-code: #2D7868; }
.rung-2 { --hint-bg: #F0F8F7; --hint-line: rgba(31, 107, 101, 0.22); --hint-ink: #1A6460; --hint-code: #1F6B65; }
.rung-3 { --hint-bg: #FDF3ED; --hint-line: rgba(193, 91, 61, 0.21); --hint-ink: #9B442B; --hint-code: #BE5739; }
@keyframes rungIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }
.hint::before { content: ""; position: absolute; left: 0; top: 11px; bottom: 11px; width: 3px; border-radius: 0 3px 3px 0; background: var(--hint-code); opacity: 0.8; }
.hint-head { display: flex; align-items: center; gap: 0.38rem; margin-bottom: 0.24rem; line-height: 1; }
.hint-code { display: inline-grid; place-items: center; padding: 0.19rem 0.38rem; border-radius: 6px; background: var(--hint-code); color: #FFFCF6; font-family: Georgia, var(--serif); font-size: 0.65rem; font-weight: 700; letter-spacing: 0.02em; }
.hint-name { font-family: var(--serif-cn); font-size: 0.86rem; font-weight: 700; color: var(--hint-ink); }
.hint-en { margin-left: 0.05rem; font-size: 0.56rem; font-weight: 800; letter-spacing: 0.125em; color: var(--hint-ink); opacity: 0.72; }
.hint-text { margin: 0; font-size: 0.835rem; line-height: 1.79; color: #29423B; }
.hint-pause { margin: 0.52rem 0 0.08rem; font-size: 0.7rem; line-height: 1.6; color: var(--ink-muted); padding-left: 0.1rem; }
.hint-complete { display: flex; align-items: flex-start; gap: 0.48rem; margin: 0.62rem 0 0.05rem; padding: 0.58rem 0.66rem; border-radius: 11px; background: linear-gradient(120deg, rgba(243, 217, 159, 0.3), rgba(240, 179, 155, 0.2)); border: 1px dashed rgba(185, 133, 45, 0.3); color: var(--ink-soft); }
.hint-complete > span { color: var(--gold); flex: none; margin-top: 0.08rem; }
.hint-complete b { display: block; font-size: 0.77rem; color: var(--ink); font-weight: 750; margin-bottom: 0.08rem; }
.hint-complete span:not(:first-child) { display: block; font-size: 0.75rem; line-height: 1.65; }
[class*="st-key-unlock_"] button { width: 100%; background: rgba(255, 253, 248, 0.55) !important; border: 1px dashed rgba(193, 91, 61, 0.48) !important; color: var(--coral-dark) !important; min-height: 2.3rem !important; font-size: 0.77rem !important; padding: 0.36rem 0.9rem !important; box-shadow: none !important; }
[class*="st-key-unlock_"] button:hover { background: var(--coral-soft) !important; border-style: solid !important; color: var(--coral-dark) !important; }
[class*="st-key-unlock_"] { margin-top: 0.38rem; margin-bottom: 0.02rem; }
.guard-footnote { display: flex; align-items: flex-start; gap: 0.52rem; margin-top: 0.78rem; padding: 0.62rem 0.78rem; border-radius: 12px; background: rgba(23, 51, 45, 0.04); border: 1px solid rgba(23, 51, 45, 0.06); color: var(--ink-muted); font-size: 0.71rem; line-height: 1.72; }
.guard-footnote-icon { color: var(--teal); flex: none; margin-top: 0.06rem; }
.guard-footnote b { color: var(--ink-soft); font-weight: 700; }

/* ---------- Reflection ---------- */
.strengths-strip { display: flex; gap: 1.05rem; align-items: flex-start; padding: 0.92rem 1.05rem 0.86rem; margin-bottom: 1rem; border-radius: 19px; background: linear-gradient(135deg, rgba(250, 240, 216, 0.8), rgba(255, 253, 248, 0.84)); border: 1px solid rgba(185, 133, 45, 0.19); }
.strengths-head { flex: 0 0 205px; display: flex; align-items: flex-start; gap: 0.55rem; }
.strengths-icon { color: var(--gold); display: inline-flex; margin-top: 0.16rem; }
.strengths-head h3 { margin: 0.17rem 0 0; font-family: var(--serif-cn); font-size: 1.05rem; color: var(--ink); line-height: 1.45; }
.strengths-head .section-kicker { color: #937021; font-size: 0.55rem; letter-spacing: 0.12em; }
.strengths-strip ul { flex: 1; list-style: none; padding: 0; margin: 0; display: grid; gap: 0.25rem; }
.strengths-strip li { position: relative; padding-left: 0.92rem; font-size: 0.79rem; line-height: 1.72; color: var(--ink-soft); }
.strengths-strip li::before { content: ""; position: absolute; left: 0.08rem; top: 0.61rem; width: 5px; height: 5px; border-radius: 50%; background: var(--gold); }
.reflection-intro h2 { margin: 0.27rem 0 0; font-family: var(--serif-cn); font-weight: 700; font-size: clamp(1.55rem, 2.25vw, 2.02rem); line-height: 1.5; letter-spacing: 0.01em; color: var(--ink); }
.reflection-intro .intro-copy { max-width: 33rem; margin-top: 0.58rem; }
.reflection-list { display: grid; gap: 0.72rem; margin-top: 1.05rem; }
.reflection-card { display: flex; gap: 0.8rem; align-items: flex-start; padding: 0.89rem 0.98rem 0.91rem 0.92rem; border-radius: 17px; background: rgba(255, 253, 248, 0.8); border: 1px solid rgba(23, 51, 45, 0.095); box-shadow: 0 15px 28px -28px rgba(23, 51, 45, 0.38); }
.r-coral { --r-accent: var(--coral); --r-soft: var(--coral-soft); }
.r-teal { --r-accent: var(--teal); --r-soft: var(--teal-soft); }
.r-gold { --r-accent: #9B7023; --r-soft: var(--gold-soft); }
.reflection-index { flex: none; width: 35px; height: 35px; display: grid; place-items: center; border-radius: 11px; background: var(--r-soft); color: var(--r-accent); font-family: Georgia, var(--serif); font-size: 0.81rem; font-weight: 700; }
.reflection-body { min-width: 0; }
.focus-tag { display: inline-block; padding: 0.16rem 0.53rem; border-radius: 999px; background: var(--r-soft); color: var(--r-accent); font-size: 0.69rem; font-weight: 750; letter-spacing: 0.035em; }
.reflection-body p { margin: 0.42rem 0 0; font-size: 0.855rem; line-height: 1.86; color: #29423B; }
[class*="st-key-notes_box"] { background: linear-gradient(160deg, rgba(255, 253, 248, 0.97), rgba(250, 245, 234, 0.95)) !important; border: 1px solid rgba(23, 51, 45, 0.11) !important; border-radius: 22px !important; padding: 1.16rem 1.1rem 1.05rem !important; box-shadow: var(--shadow-card) !important; }
.notes-head { display: flex; gap: 0.58rem; align-items: flex-start; margin-bottom: 0.3rem; }
.notes-icon { flex: none; width: 34px; height: 34px; display: grid; place-items: center; color: var(--coral); background: var(--coral-soft); border-radius: 11px; }
.notes-head h3 { margin: 0.21rem 0 0.21rem; font-family: var(--serif-cn); font-size: 1.28rem; font-weight: 700; color: var(--ink); }
.notes-head p { margin: 0 0 0.25rem; font-size: 0.75rem; line-height: 1.7; color: var(--ink-muted); }
[class*="st-key-notes_box"] .stTextArea { margin-top: 0.08rem; }
[class*="st-key-notes_box"] .stTextArea textarea { font-family: var(--sans) !important; font-size: 0.87rem !important; line-height: 1.78 !important; padding: 0.74rem 0.82rem !important; background: rgba(255, 255, 255, 0.72) !important; }
[class*="st-key-notes_box"] .stTextArea > label p { font-size: 0.76rem; font-weight: 700; color: var(--ink-soft); }
[class*="st-key-notes_box"] .stDownloadButton button { width: 100%; font-size: 0.83rem !important; min-height: 2.7rem !important; margin-top: 0.24rem; }
[class*="st-key-notes_box"] [data-testid="stCaptionContainer"] p { font-size: 0.7rem; line-height: 1.68; color: var(--ink-muted); }
.notes-next { margin-top: 0.68rem; padding-top: 0.68rem; border-top: 1px dashed rgba(23, 51, 45, 0.15); }
.notes-next b { display: flex; align-items: center; gap: 0.38rem; font-size: 0.78rem; color: var(--ink); margin-bottom: 0.22rem; }
.notes-next p { margin: 0; font-size: 0.75rem; line-height: 1.75; color: var(--ink-soft); }

/* ---------- Responsive adjustments ---------- */
@media (max-width: 1180px) {
  .hero-art { flex-basis: 300px; }
  .metric-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .metric-card { min-height: 195px; }
}
@media (max-width: 980px) {
  .block-container { padding-left: 1.25rem !important; padding-right: 1.25rem !important; }
  .hero { gap: 1rem; }
  .hero-art { flex-basis: 280px; }
  .principle-grid { grid-template-columns: 1fr; }
  .report-header { flex-direction: column; }
  .guard-card { margin-top: 0; }
}
@media (max-width: 760px) {
  .hero-art { display: none; }
  .metric-grid { grid-template-columns: 1fr; }
  .strengths-strip { flex-direction: column; gap: 0.5rem; }
  .strengths-head { flex-basis: auto; }
  .composer-head { flex-direction: column; gap: 0.45rem; }
  .section-intro { flex-direction: column; align-items: flex-start; }
  .local-badge { margin-bottom: 0; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
</style>
"""
