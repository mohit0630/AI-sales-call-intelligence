import streamlit as st
import os
import tempfile
import pandas as pd
from transcriber import transcribe_audio
from analyzer import analyze_sales_call
from database import init_database, save_call, get_all_calls, get_analytics
from pdf_report import generate_pdf_report

st.set_page_config(
    page_title="CallIQ — Sales Intelligence Platform",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

init_database()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, .stApp { background: #0A0C10; color: #C9D1D9; font-family: 'IBM Plex Sans', sans-serif; }
#MainMenu, footer, header, .stDeployButton { display: none !important; }
.block-container { padding: 0 !important; max-width: 100% !important; }
section[data-testid="stSidebar"] { display: none; }

.navbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 18px 56px; background: #0D1117; border-bottom: 1px solid #1C2128;
}
.nav-logo { font-family: 'IBM Plex Mono', monospace; font-size: 1.1rem; font-weight: 500; color: #E6EDF3; letter-spacing: 2px; }
.nav-status { display: flex; align-items: center; gap: 6px; font-size: 0.72rem; color: #484F58; font-family: 'IBM Plex Mono', monospace; }
.status-dot { width: 6px; height: 6px; border-radius: 50%; background: #3FB950; box-shadow: 0 0 6px rgba(63,185,80,0.5); }

.page-header { padding: 40px 56px 28px; border-bottom: 1px solid #1C2128; }
.page-tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.65rem; color: #484F58; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 10px; }
.page-title { font-size: 1.7rem; font-weight: 600; color: #E6EDF3; letter-spacing: -0.5px; margin-bottom: 4px; }
.page-sub { font-size: 0.85rem; color: #484F58; font-weight: 300; line-height: 1.6; }

.kpi-bar { display: flex; gap: 0; border-bottom: 1px solid #1C2128; background: #0D1117; }
.kpi-item { padding: 18px 28px; border-right: 1px solid #1C2128; flex: 1; }
.kpi-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.62rem; color: #484F58; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 5px; }
.kpi-value { font-family: 'IBM Plex Mono', monospace; font-size: 1.3rem; font-weight: 500; color: #E6EDF3; }
.kpi-sub { font-size: 0.7rem; color: #3FB950; margin-top: 2px; font-family: 'IBM Plex Mono', monospace; }

.stTabs [data-baseweb="tab-list"] { background: #0D1117 !important; border-bottom: 1px solid #1C2128 !important; padding: 0 56px !important; gap: 0 !important; }
.stTabs [data-baseweb="tab"] { background: transparent !important; color: #484F58 !important; font-family: 'IBM Plex Sans', sans-serif !important; font-size: 0.82rem !important; font-weight: 500 !important; padding: 14px 20px !important; border-bottom: 1px solid transparent !important; border-radius: 0 !important; }
.stTabs [aria-selected="true"] { color: #E6EDF3 !important; border-bottom-color: #E6EDF3 !important; }
.stTabs [data-baseweb="tab-panel"] { padding: 32px 56px !important; background: transparent !important; }

.upload-label { font-size: 0.72rem; font-weight: 500; color: #8B949E; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 8px; font-family: 'IBM Plex Mono', monospace; }
.stFileUploader { background: #0D1117 !important; border: 1px solid #1C2128 !important; border-radius: 5px !important; }

.stButton > button { background: #E6EDF3 !important; color: #0A0C10 !important; font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important; font-size: 0.85rem !important; border: none !important; padding: 11px 28px !important; border-radius: 4px !important; width: 100% !important; transition: all 0.15s !important; }
.stButton > button:hover { background: #FFFFFF !important; }

.score-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: #1C2128; border: 1px solid #1C2128; border-radius: 5px; overflow: hidden; margin-bottom: 1px; }
.score-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: #1C2128; border: 1px solid #1C2128; border-radius: 5px; overflow: hidden; margin-bottom: 20px; }
.score-cell { background: #0D1117; padding: 18px 20px; }
.score-cell-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #484F58; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 8px; }
.score-cell-value { font-family: 'IBM Plex Mono', monospace; font-size: 1.7rem; font-weight: 500; line-height: 1; }
.score-cell-sub { font-size: 0.7rem; color: #484F58; margin-top: 4px; }
.c-green { color: #3FB950; } .c-yellow { color: #D29922; } .c-red { color: #F85149; } .c-white { color: #E6EDF3; } .c-blue { color: #58A6FF; }

.sec-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #484F58; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px solid #1C2128; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; }
.tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; padding: 4px 10px; border-radius: 3px; }
.t-red  { background: rgba(248,81,73,0.08);  color: #F85149; border: 1px solid rgba(248,81,73,0.15); }
.t-grn  { background: rgba(63,185,80,0.08);  color: #3FB950; border: 1px solid rgba(63,185,80,0.15); }
.t-prp  { background: rgba(188,140,255,0.08);color: #BC8CFF; border: 1px solid rgba(188,140,255,0.15); }

.txt-box { background: #0D1117; border: 1px solid #1C2128; border-radius: 4px; padding: 12px 14px; font-size: 0.82rem; color: #8B949E; line-height: 1.8; }
.txt-box-scroll { max-height: 150px; overflow-y: auto; }

.outcome-pill { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 3px; font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; font-weight: 500; }
.op-green  { background: rgba(63,185,80,0.08);  color: #3FB950; border: 1px solid rgba(63,185,80,0.2); }
.op-yellow { background: rgba(210,153,34,0.08); color: #D29922; border: 1px solid rgba(210,153,34,0.2); }
.op-red    { background: rgba(248,81,73,0.08);  color: #F85149; border: 1px solid rgba(248,81,73,0.2); }
.op-blue   { background: rgba(88,166,255,0.08); color: #58A6FF; border: 1px solid rgba(88,166,255,0.2); }

.perf-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.perf-row-item { background: #0D1117; border: 1px solid #1C2128; border-radius: 4px; padding: 12px 14px; }
.perf-item-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #484F58; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 7px; }
.perf-track { height: 2px; background: #1C2128; border-radius: 1px; overflow: hidden; margin-bottom: 5px; }
.perf-fill  { height: 100%; background: #E6EDF3; border-radius: 1px; }
.perf-num   { font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; color: #8B949E; }

.reason-block { border-radius: 4px; padding: 14px; }
.rb-green { background: rgba(63,185,80,0.04);  border: 1px solid rgba(63,185,80,0.12); }
.rb-red   { background: rgba(248,81,73,0.04);  border: 1px solid rgba(248,81,73,0.12); }
.rb-yel   { background: rgba(210,153,34,0.04); border: 1px solid rgba(210,153,34,0.12); }
.reason-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 7px; display: flex; align-items: center; gap: 6px; }
.reason-body  { font-size: 0.82rem; color: #8B949E; line-height: 1.7; }

.nba { background: #0D1117; border: 1px solid #1C2128; border-left: 3px solid #E6EDF3; border-radius: 0 4px 4px 0; padding: 14px 18px; margin-bottom: 20px; }
.nba-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #484F58; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px; }
.nba-text  { font-size: 0.86rem; color: #C9D1D9; line-height: 1.6; }

.talk-track { height: 5px; border-radius: 3px; background: #1C2128; overflow: hidden; display: flex; margin: 6px 0; }
.talk-rep-fill  { background: #E6EDF3; height: 100%; }
.talk-cust-fill { background: #484F58; height: 100%; }
.talk-legend { display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; color: #484F58; }

.email-wrap { background: #0D1117; border: 1px solid #1C2128; border-radius: 4px; overflow: hidden; }
.email-meta { padding: 10px 14px; border-bottom: 1px solid #1C2128; background: #0A0C10; }
.email-meta-row { font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; color: #484F58; margin-bottom: 3px; }
.email-meta-row span { color: #8B949E; }
.email-body-text { padding: 14px; font-size: 0.82rem; color: #8B949E; line-height: 1.9; white-space: pre-wrap; }

.tip-item { display: flex; gap: 12px; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #1C2128; }
.tip-item:last-child { border-bottom: none; }
.tip-index { font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; color: #484F58; min-width: 20px; margin-top: 1px; }
.tip-content { font-size: 0.83rem; color: #8B949E; line-height: 1.6; }

.stSuccess { background: rgba(63,185,80,0.06) !important; border: 1px solid rgba(63,185,80,0.15) !important; color: #3FB950 !important; border-radius: 4px !important; font-size: 0.82rem !important; }
.stError   { background: rgba(248,81,73,0.06) !important; border: 1px solid rgba(248,81,73,0.15) !important; border-radius: 4px !important; }
.stSpinner > div { border-top-color: #8B949E !important; }

.stMetric { background: #0D1117 !important; border: 1px solid #1C2128 !important; border-radius: 4px !important; padding: 16px !important; }
[data-testid="stMetricValue"] { font-family: 'IBM Plex Mono', monospace !important; color: #E6EDF3 !important; font-size: 1.5rem !important; }
[data-testid="stMetricLabel"] { color: #484F58 !important; font-size: 0.62rem !important; text-transform: uppercase !important; letter-spacing: 1.5px !important; font-family: 'IBM Plex Mono', monospace !important; }
hr { border-color: #1C2128 !important; }
.stDataFrame { border: 1px solid #1C2128 !important; border-radius: 4px !important; }
audio { width: 100%; border-radius: 4px; filter: invert(1) hue-rotate(180deg); margin: 10px 0; }

.stTextInput > div > div { background: #0D1117 !important; border: 1px solid #1C2128 !important; border-radius: 4px !important; color: #8B949E !important; }
.stSelectbox > div > div { background: #0D1117 !important; border: 1px solid #1C2128 !important; border-radius: 4px !important; color: #8B949E !important; }

.info-card { background: #0D1117; border: 1px solid #1C2128; border-radius: 4px; padding: 18px; margin-bottom: 10px; }
.info-card-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #484F58; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid #1C2128; }
.info-row { display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px solid #1C2128; font-size: 0.78rem; }
.info-row:last-child { border-bottom: none; }
.info-key { color: #484F58; }
.info-val { color: #8B949E; font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; }
.badge-on { background: rgba(63,185,80,0.08); color: #3FB950; border: 1px solid rgba(63,185,80,0.2); padding: 2px 8px; border-radius: 3px; font-family: 'IBM Plex Mono', monospace; font-size: 0.62rem; }
.step-item { display: flex; gap: 12px; padding: 7px 0; border-bottom: 1px solid #1C2128; align-items: flex-start; }
.step-item:last-child { border-bottom: none; }
.step-num  { font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; color: #484F58; min-width: 18px; }
.step-text { font-size: 0.78rem; color: #8B949E; line-height: 1.5; }
.step-sub  { font-size: 0.7rem; color: #484F58; margin-top: 2px; }
</style>
""", unsafe_allow_html=True)


# ── HELPERS ───────────────────────────────────────────────────────────────────
def score_color(s):
    if s >= 7: return "c-green"
    if s >= 4: return "c-yellow"
    return "c-red"

def win_color(p):
    if p >= 60: return "c-green"
    if p >= 35: return "c-yellow"
    return "c-red"

def risk_info(r):
    r = r.lower() if r else "medium"
    if r == "low":  return "c-green",  "LOW"
    if r == "high": return "c-red",    "HIGH"
    return "c-yellow", "MEDIUM"

def sentiment_sym(s):
    return {"positive": "↑", "negative": "↓", "neutral": "→"}.get(s.lower(), "→")

def outcome_info(o):
    o = o.lower()
    if "not" in o:    return "op-red",    "✕", o.replace("_", " ").upper()
    if "follow" in o: return "op-yellow", "◷", o.replace("_", " ").upper()
    if "closed" in o: return "op-blue",   "✓", o.replace("_", " ").upper()
    return "op-green", "↗", o.replace("_", " ").upper()

def is_empty(v):
    return not v or str(v).strip().lower() in ["n/a", "none", "null", ""]

def make_tags(items, css_class):
    return "".join([f'<span class="tag {css_class}">{i}</span>' for i in items])


# ── NAVBAR ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="navbar">
    <div class="nav-logo">◈ CALLIQ</div>
    <div class="nav-status">
        <div class="status-dot"></div>
        ALL SYSTEMS OPERATIONAL
    </div>
</div>
""", unsafe_allow_html=True)


# ── PAGE HEADER ───────────────────────────────────────────────────────────────
analytics = get_analytics()

st.markdown("""
<div class="page-header">
    <div class="page-tag">Sales Intelligence Platform</div>
    <div class="page-title">Call Analysis & Coaching</div>
    <div class="page-sub">Upload a sales recording to extract objections, sentiment, win probability, and AI coaching recommendations.</div>
</div>
""", unsafe_allow_html=True)


# ── KPI BAR ───────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="kpi-bar">
    <div class="kpi-item">
        <div class="kpi-label">Total Calls</div>
        <div class="kpi-value">{analytics['total_calls']}</div>
        <div class="kpi-sub">Analyzed</div>
    </div>
    <div class="kpi-item">
        <div class="kpi-label">Avg Sales Score</div>
        <div class="kpi-value">{analytics['avg_sales_score']}</div>
        <div class="kpi-sub">Out of 10</div>
    </div>
    <div class="kpi-item">
        <div class="kpi-label">Avg Win Probability</div>
        <div class="kpi-value">{analytics.get('avg_win_probability', 0)}%</div>
        <div class="kpi-sub">Close rate</div>
    </div>
    <div class="kpi-item">
        <div class="kpi-label">Best Score</div>
        <div class="kpi-value">{analytics['best_score']}</div>
        <div class="kpi-sub">Peak performance</div>
    </div>
    <div class="kpi-item">
        <div class="kpi-label">Languages</div>
        <div class="kpi-value">3</div>
        <div class="kpi-sub">EN · HI · Hinglish</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["  Analyze Call  ", "  Dashboard  "])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — ANALYZE
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    main_col, side_col = st.columns([2.2, 1])

    with main_col:
        st.markdown('<div class="upload-label">Sales Rep Name</div>', unsafe_allow_html=True)
        rep_name = st.text_input(
            "",
            placeholder="Enter rep name (e.g. Rahul Sharma)",
            label_visibility="collapsed",
            key="rep_name_input"
        )

        st.markdown('<div class="upload-label" style="margin-top:16px">Audio File</div>', unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "",
            type=["mp3", "wav", "m4a", "ogg"],
            label_visibility="collapsed"
        )

        if uploaded:
            st.audio(uploaded)
            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Run Analysis"):
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded.name)[1]) as tmp:
                    tmp.write(uploaded.read())
                    tmp_path = tmp.name

                try:
                    with st.spinner("Transcribing..."):
                        t_data     = transcribe_audio(tmp_path)
                        transcript = t_data["text"]
                    st.success("Transcription complete")

                    with st.spinner("Analyzing..."):
                        insights = analyze_sales_call(transcript)
                    st.success("Analysis complete")

                    save_call(
                        filename   = uploaded.name,
                        transcript = transcript,
                        insights   = insights,
                        rep_name   = rep_name if rep_name else "Unknown"
                    )

                    s       = insights.get("sales_score", 0)
                    ss      = insights.get("sentiment_score", 0)
                    sen     = insights.get("sentiment", "neutral")
                    lang    = insights.get("language", "")
                    win_p   = insights.get("win_probability", 0)
                    risk    = insights.get("deal_risk_level", "medium")
                    outcome = insights.get("call_outcome", "")
                    tr      = insights.get("talk_ratio", {})
                    rep_p   = tr.get("rep_percentage", 50)
                    cust_p  = tr.get("customer_percentage", 50)
                    o_cls, o_sym, o_lbl = outcome_info(outcome)
                    r_cls, r_lbl        = risk_info(risk)

                    # ── SCORE ROW 1 ──────────────────────────────────────────
                    st.markdown(f"""
                    <div class="score-grid" style="margin-top:20px">
                        <div class="score-cell">
                            <div class="score-cell-label">Sales Score</div>
                            <div class="score-cell-value {score_color(s)}">{s}<span style="font-size:0.9rem;color:#484F58">/10</span></div>
                            <div class="score-cell-sub">Call quality</div>
                        </div>
                        <div class="score-cell">
                            <div class="score-cell-label">Win Probability</div>
                            <div class="score-cell-value {win_color(win_p)}">{win_p}<span style="font-size:0.9rem;color:#484F58">%</span></div>
                            <div class="score-cell-sub">Close likelihood</div>
                        </div>
                        <div class="score-cell">
                            <div class="score-cell-label">Sentiment Score</div>
                            <div class="score-cell-value {score_color(ss)}">{ss}<span style="font-size:0.9rem;color:#484F58">/10</span></div>
                            <div class="score-cell-sub">Customer mood</div>
                        </div>
                        <div class="score-cell">
                            <div class="score-cell-label">Deal Risk</div>
                            <div class="score-cell-value {r_cls}" style="font-size:1.1rem;margin-top:6px">{r_lbl}</div>
                            <div class="score-cell-sub">Risk level</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # ── SCORE ROW 2 ──────────────────────────────────────────
                    st.markdown(f"""
                    <div class="score-grid-3" style="margin-top:1px">
                        <div class="score-cell">
                            <div class="score-cell-label">Sentiment</div>
                            <div class="score-cell-value c-white" style="font-size:1rem;margin-top:5px">{sentiment_sym(sen)}  {sen.upper()}</div>
                            <div class="score-cell-sub">Detected tone</div>
                        </div>
                        <div class="score-cell">
                            <div class="score-cell-label">Language</div>
                            <div class="score-cell-value c-white" style="font-size:1rem;margin-top:5px">{lang.upper()}</div>
                            <div class="score-cell-sub">Auto detected</div>
                        </div>
                        <div class="score-cell">
                            <div class="score-cell-label">Talk Ratio</div>
                            <div class="talk-track">
                                <div class="talk-rep-fill" style="width:{rep_p}%"></div>
                                <div class="talk-cust-fill" style="width:{cust_p}%"></div>
                            </div>
                            <div class="talk-legend">
                                <span style="color:#8B949E">Rep {rep_p}%</span>
                                <span>Customer {cust_p}%</span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # ── NEXT BEST ACTION ─────────────────────────────────────
                    nba = insights.get("next_best_action", "")
                    if not is_empty(nba):
                        st.markdown(f"""
                        <div class="nba">
                            <div class="nba-label">Next Best Action</div>
                            <div class="nba-text">{nba}</div>
                        </div>""", unsafe_allow_html=True)

                    # ── CONTENT COLUMNS ──────────────────────────────────────
                    cl, cr = st.columns([1.1, 1])

                    with cl:
                        st.markdown('<div class="sec-label">Transcript</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="txt-box txt-box-scroll">{transcript}</div>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)

                        st.markdown('<div class="sec-label">Summary</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="txt-box" style="color:#58A6FF">{insights.get("call_summary", "")}</div>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)

                        st.markdown('<div class="sec-label">Call Outcome</div>', unsafe_allow_html=True)
                        st.markdown(f'<span class="outcome-pill {o_cls}">{o_sym}  {o_lbl}</span>', unsafe_allow_html=True)

                    with cr:
                        # Objections
                        st.markdown('<div class="sec-label">Objections</div>', unsafe_allow_html=True)
                        objs = insights.get("objections", [])
                        if objs:
                            st.markdown(f'<div class="tags">{make_tags(objs, "t-red")}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<span style="font-size:0.78rem;color:#484F58">None detected</span>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)

                        # Buying Signals
                        st.markdown('<div class="sec-label">Buying Signals</div>', unsafe_allow_html=True)
                        sigs = insights.get("buying_signals", [])
                        if sigs:
                            st.markdown(f'<div class="tags">{make_tags(sigs, "t-grn")}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<span style="font-size:0.78rem;color:#484F58">None detected</span>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)

                        # Competitor Mentions
                        st.markdown('<div class="sec-label">Competitor Mentions</div>', unsafe_allow_html=True)
                        comps = insights.get("competitor_mentions", [])
                        if comps:
                            st.markdown(f'<div class="tags">{make_tags(comps, "t-prp")}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<span style="font-size:0.78rem;color:#484F58">None mentioned</span>', unsafe_allow_html=True)
                        st.markdown("<br>", unsafe_allow_html=True)

                        # Rep Performance
                        st.markdown('<div class="sec-label">Rep Performance</div>', unsafe_allow_html=True)
                        rep = insights.get("rep_performance", {})
                        ls  = rep.get("listening_score", 0)
                        es  = rep.get("empathy_score", 0)
                        pk  = rep.get("product_knowledge", 0)
                        ca  = rep.get("closing_attempt", False)
                        ca_color = "#3FB950" if ca else "#F85149"
                        ca_text  = "YES" if ca else "NO"
                        st.markdown(f"""
                        <div class="perf-grid">
                            <div class="perf-row-item">
                                <div class="perf-item-label">Listening</div>
                                <div class="perf-track"><div class="perf-fill" style="width:{ls*10}%"></div></div>
                                <div class="perf-num">{ls}/10</div>
                            </div>
                            <div class="perf-row-item">
                                <div class="perf-item-label">Empathy</div>
                                <div class="perf-track"><div class="perf-fill" style="width:{es*10}%"></div></div>
                                <div class="perf-num">{es}/10</div>
                            </div>
                            <div class="perf-row-item">
                                <div class="perf-item-label">Product Knowledge</div>
                                <div class="perf-track"><div class="perf-fill" style="width:{pk*10}%"></div></div>
                                <div class="perf-num">{pk}/10</div>
                            </div>
                            <div class="perf-row-item">
                                <div class="perf-item-label">Closing Attempt</div>
                                <div style="margin-top:8px;font-family:'IBM Plex Mono',monospace;font-size:0.8rem;color:{ca_color}">
                                    {ca_text}
                                </div>
                            </div>
                        </div>""", unsafe_allow_html=True)

                    # ── DECISION ANALYSIS ────────────────────────────────────
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sec-label">Decision Analysis</div>', unsafe_allow_html=True)
                    reason     = insights.get("outcome_reason", {})
                    agreed     = reason.get("agreed", "")
                    not_agreed = reason.get("not_agreed", "")
                    turning    = reason.get("key_turning_point", "")

                    ra, rb = st.columns(2)
                    with ra:
                        if not is_empty(agreed):
                            st.markdown(f'<div class="reason-block rb-green"><div class="reason-label" style="color:#3FB950">✓ Why They Agreed</div><div class="reason-body">{agreed}</div></div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div style="border:1px solid #1C2128;border-radius:4px;padding:16px;text-align:center"><span style="font-size:0.75rem;color:#484F58">No agreement signals found</span></div>', unsafe_allow_html=True)

                    with rb:
                        if not is_empty(not_agreed):
                            st.markdown(f'<div class="reason-block rb-red"><div class="reason-label" style="color:#F85149">✕ Why They Did Not Agree</div><div class="reason-body">{not_agreed}</div></div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div style="border:1px solid #1C2128;border-radius:4px;padding:16px;text-align:center"><span style="font-size:0.75rem;color:#484F58">No rejection signals found</span></div>', unsafe_allow_html=True)

                    if not is_empty(turning):
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown(f'<div class="reason-block rb-yel"><div class="reason-label" style="color:#D29922">◈ Key Turning Point</div><div class="reason-body">{turning}</div></div>', unsafe_allow_html=True)

                    # ── COACHING ─────────────────────────────────────────────
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sec-label">Coaching Recommendations</div>', unsafe_allow_html=True)
                    tips      = insights.get("suggestions", [])
                    tips_html = '<div class="txt-box" style="padding:0 14px">'
                    for i, tip in enumerate(tips, 1):
                        tips_html += f'<div class="tip-item"><div class="tip-index">0{i}</div><div class="tip-content">{tip}</div></div>'
                    tips_html += "</div>"
                    st.markdown(tips_html, unsafe_allow_html=True)

                    # ── FOLLOW-UP EMAIL ──────────────────────────────────────
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sec-label">AI Generated Follow-Up Email</div>', unsafe_allow_html=True)
                    email = insights.get("follow_up_email", {})
                    subj  = email.get("subject", "")
                    body  = email.get("body", "")

                    if not is_empty(subj):
                        st.markdown(f"""
                        <div class="email-wrap">
                            <div class="email-meta">
                                <div class="email-meta-row">To: <span>prospect@company.com</span></div>
                                <div class="email-meta-row">Subject: <span>{subj}</span></div>
                            </div>
                            <div class="email-body-text">{body}</div>
                        </div>""", unsafe_allow_html=True)

                        st.markdown("<br>", unsafe_allow_html=True)
                        if st.button("Copy Email"):
                            st.code(f"Subject: {subj}\n\n{body}", language="text")

                    # ── PDF DOWNLOAD ─────────────────────────────────────────
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="sec-label">Export Report</div>', unsafe_allow_html=True)
                    pdf_bytes = generate_pdf_report(
                        call_data  = {
                            "filename":   uploaded.name,
                            "rep_name":   rep_name if rep_name else "Unknown",
                            "created_at": ""
                        },
                        insights   = insights,
                        transcript = transcript
                    )
                    st.download_button(
                        label     = "Download PDF Report",
                        data      = pdf_bytes,
                        file_name = f"calliq_report_{uploaded.name.split('.')[0]}.pdf",
                        mime      = "application/pdf"
                    )

                except Exception as e:
                    st.error(f"Error: {str(e)}")
                finally:
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)

    with side_col:
        st.markdown("""
        <div class="info-card" style="margin-top:0">
            <div class="info-card-label">System Status</div>
            <div class="info-row"><span class="info-key">Speech Engine</span><span class="badge-on">ONLINE</span></div>
            <div class="info-row"><span class="info-key">AI Model</span><span class="badge-on">ONLINE</span></div>
            <div class="info-row"><span class="info-key">Database</span><span class="badge-on">ONLINE</span></div>
            <div class="info-row"><span class="info-key">Model</span><span class="info-val">LLaMA 3.3 70B</span></div>
            <div class="info-row"><span class="info-key">Transcription</span><span class="info-val">Whisper</span></div>
        </div>

        <div class="info-card">
            <div class="info-card-label">Pipeline</div>
            <div class="step-item"><div class="step-num">01</div><div><div class="step-text">Enter Rep Name</div><div class="step-sub">Track by rep</div></div></div>
            <div class="step-item"><div class="step-num">02</div><div><div class="step-text">Upload Audio</div><div class="step-sub">MP3, WAV, M4A, OGG</div></div></div>
            <div class="step-item"><div class="step-num">03</div><div><div class="step-text">Run Analysis</div><div class="step-sub">AI processes call</div></div></div>
            <div class="step-item"><div class="step-num">04</div><div><div class="step-text">Download PDF</div><div class="step-sub">Share with team</div></div></div>
        </div>

        <div class="info-card">
            <div class="info-card-label">What Gets Analyzed</div>
            <div class="info-row"><span class="info-key">Sales Score</span><span class="info-val">1–10</span></div>
            <div class="info-row"><span class="info-key">Win Probability</span><span class="info-val">0–100%</span></div>
            <div class="info-row"><span class="info-key">Deal Risk</span><span class="info-val">L / M / H</span></div>
            <div class="info-row"><span class="info-key">Talk Ratio</span><span class="info-val">Rep vs Customer</span></div>
            <div class="info-row"><span class="info-key">Objections</span><span class="info-val">Auto detected</span></div>
            <div class="info-row"><span class="info-key">Buying Signals</span><span class="info-val">Auto detected</span></div>
            <div class="info-row"><span class="info-key">Competitors</span><span class="info-val">Auto detected</span></div>
            <div class="info-row"><span class="info-key">Rep Performance</span><span class="info-val">4 metrics</span></div>
            <div class="info-row"><span class="info-key">Decision Analysis</span><span class="info-val">Why agreed/not</span></div>
            <div class="info-row"><span class="info-key">Follow-up Email</span><span class="info-val">AI generated</span></div>
            <div class="info-row"><span class="info-key">PDF Export</span><span class="info-val">Full report</span></div>
        </div>
        """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — DASHBOARD
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    analytics = get_analytics()
    calls     = get_all_calls()

    if analytics["total_calls"] == 0:
        st.markdown("""
        <div style="text-align:center;padding:80px;border:1px solid #1C2128;border-radius:5px;margin-top:24px">
            <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;color:#484F58;letter-spacing:2px;text-transform:uppercase;margin-bottom:12px">No Data</div>
            <div style="font-size:1.1rem;font-weight:500;color:#8B949E;margin-bottom:6px">No calls analyzed yet</div>
            <div style="font-size:0.82rem;color:#484F58">Analyze your first call to populate this dashboard</div>
        </div>""", unsafe_allow_html=True)
    else:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Calls",     analytics["total_calls"])
        k2.metric("Avg Sales Score", f"{analytics['avg_sales_score']}/10")
        k3.metric("Avg Win Prob",    f"{analytics.get('avg_win_probability', 0)}%")
        k4.metric("Best Score",      f"{analytics['best_score']}/10")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SEARCH & FILTER ──────────────────────────────────────────────────
        st.markdown('<div class="sec-label">Search & Filter</div>', unsafe_allow_html=True)
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            search_rep = st.text_input("", placeholder="Search by rep name...", label_visibility="collapsed", key="search_rep")
        with f2:
            filter_sentiment = st.selectbox("", ["All Sentiments", "positive", "negative", "neutral"], label_visibility="collapsed", key="f_sent")
        with f3:
            filter_outcome = st.selectbox("", ["All Outcomes", "interested", "not_interested", "follow_up_needed", "closed"], label_visibility="collapsed", key="f_out")
        with f4:
            filter_risk = st.selectbox("", ["All Risk Levels", "low", "medium", "high"], label_visibility="collapsed", key="f_risk")

        filtered = calls
        if search_rep:
            filtered = [c for c in filtered if search_rep.lower() in str(c.get("rep_name", "")).lower()]
        if filter_sentiment != "All Sentiments":
            filtered = [c for c in filtered if c.get("sentiment", "") == filter_sentiment]
        if filter_outcome != "All Outcomes":
            filtered = [c for c in filtered if c.get("call_outcome", "") == filter_outcome]
        if filter_risk != "All Risk Levels":
            filtered = [c for c in filtered if c.get("deal_risk_level", "") == filter_risk]

        st.markdown(f'<div style="font-family:IBM Plex Mono,monospace;font-size:0.68rem;color:#484F58;margin:8px 0">{len(filtered)} calls found</div>', unsafe_allow_html=True)

        st.markdown('<div class="sec-label">All Calls</div>', unsafe_allow_html=True)
        if filtered:
            rows = []
            for c in filtered:
                rows.append({
                    "ID":             c["id"],
                    "Rep":            c.get("rep_name", "—"),
                    "File":           c["filename"],
                    "Language":       c["language"].upper() if c["language"] else "",
                    "Sentiment":      c["sentiment"].capitalize() if c["sentiment"] else "",
                    "Sent. Score":    f"{c['sentiment_score']}/10",
                    "Sales Score":    f"{c['sales_score']}/10",
                    "Win %":          f"{c['win_probability']}%",
                    "Risk":           c["deal_risk_level"].upper() if c["deal_risk_level"] else "",
                    "Outcome":        c["call_outcome"].replace("_", " ").title() if c["call_outcome"] else "",
                    "Objections":     ", ".join(c["objections"]) if c["objections"] else "—",
                    "Buying Signals": ", ".join(c["buying_signals"]) if c["buying_signals"] else "—",
                    "Competitors":    ", ".join(c["competitor_mentions"]) if c["competitor_mentions"] else "—",
                    "Listening":      f"{c['listening_score']}/10",
                    "Empathy":        f"{c['empathy_score']}/10",
                    "Product Know":   f"{c['product_knowledge']}/10",
                    "Closing":        "Yes" if c["closing_attempt"] else "No",
                    "Talk Rep":       f"{c.get('talk_rep', 0)}%",
                    "Talk Customer":  f"{c.get('talk_customer', 0)}%",
                    "Next Action":    c.get("next_best_action", "—"),
                    "Summary":        c.get("call_summary", "—"),
                    "Date":           c["created_at"]
                })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label     = "Export to CSV",
                data      = csv,
                file_name = "calliq_calls_export.csv",
                mime      = "text/csv"
            )
        else:
            st.markdown('<div style="padding:24px;border:1px solid #1C2128;border-radius:4px;text-align:center;font-size:0.82rem;color:#484F58">No calls match the current filters</div>', unsafe_allow_html=True)