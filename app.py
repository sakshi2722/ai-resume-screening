import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.file_reader import extract_text
from utils.text_cleaner import clean_text
from utils.skill_extractor import extract_skills, get_matching_skills, get_missing_skills
from utils.scorer import calculate_match_score, rank_resumes
from utils.database import init_db, save_result, get_all_results, clear_results

# ── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)
init_db()

st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Background ── */
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.05) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255,255,255,0.1);
}
[data-testid="stSidebar"] * { color: #e0e0e0 !important; }

/* ── Hero Banner ── */
.hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 20px;
    padding: 48px 40px;
    text-align: center;
    margin-bottom: 32px;
    box-shadow: 0 20px 60px rgba(102,126,234,0.4);
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 700;
    color: white;
    margin: 0 0 12px 0;
    letter-spacing: -1px;
}
.hero p {
    font-size: 1.1rem;
    color: rgba(255,255,255,0.85);
    margin: 0;
}

/* ── Glass Cards ── */
.glass-card {
    background: rgba(255,255,255,0.07);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 20px;
    transition: transform 0.2s, box-shadow 0.2s;
}
.glass-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 40px rgba(0,0,0,0.3);
}

/* ── Section Labels ── */
.section-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #a78bfa;
    margin-bottom: 8px;
}
.section-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: white;
    margin-bottom: 20px;
}

/* ── Rank Card ── */
.rank-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
}
.rank-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    border-radius: 4px 0 0 4px;
}
.rank-card.strong::before { background: #10b981; }
.rank-card.partial::before { background: #f59e0b; }
.rank-card.weak::before   { background: #ef4444; }

.rank-number {
    font-size: 2.5rem;
    font-weight: 800;
    color: rgba(255,255,255,0.15);
    position: absolute;
    top: 16px; right: 24px;
    line-height: 1;
}
.candidate-name {
    font-size: 1.1rem;
    font-weight: 600;
    color: white;
    margin-bottom: 4px;
}
.score-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    margin-bottom: 16px;
}
.score-badge.strong { background: rgba(16,185,129,0.2); color: #10b981; border: 1px solid #10b981; }
.score-badge.partial { background: rgba(245,158,11,0.2); color: #f59e0b; border: 1px solid #f59e0b; }
.score-badge.weak   { background: rgba(239,68,68,0.2);  color: #ef4444; border: 1px solid #ef4444; }

/* ── Skill Pills ── */
.skill-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 500;
    margin: 3px;
}
.skill-match { background: rgba(16,185,129,0.15); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.3); }
.skill-miss  { background: rgba(239,68,68,0.15);  color: #fca5a5; border: 1px solid rgba(239,68,68,0.3); }

/* ── Score Meter ── */
.score-bar-bg {
    background: rgba(255,255,255,0.1);
    border-radius: 8px;
    height: 10px;
    margin: 8px 0 16px 0;
    overflow: hidden;
}
.score-bar-fill {
    height: 100%;
    border-radius: 8px;
    transition: width 0.8s ease;
}

/* ── Stat Box ── */
.stat-box {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
}
.stat-number {
    font-size: 2rem;
    font-weight: 700;
    color: #a78bfa;
}
.stat-label {
    font-size: 0.8rem;
    color: rgba(255,255,255,0.5);
    margin-top: 4px;
}

.stTextArea textarea {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important;
    color: white !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextArea textarea:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 3px rgba(102,126,234,0.2) !important;
}
.stTextArea label { color: rgba(255,255,255,0.7) !important; }

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.04) !important;
    border: 2px dashed rgba(255,255,255,0.2) !important;
    border-radius: 12px !important;
    padding: 20px !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #667eea !important;
}
[data-testid="stFileUploader"] * { color: rgba(255,255,255,0.7) !important; }

/* Primary button */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 32px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    box-shadow: 0 8px 24px rgba(102,126,234,0.4) !important;
    transition: all 0.2s !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 32px rgba(102,126,234,0.6) !important;
}

/* Secondary button */
.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.08) !important;
    color: rgba(255,255,255,0.8) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important;
}

/* Download button */
.stDownloadButton > button {
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    box-shadow: 0 8px 24px rgba(16,185,129,0.3) !important;
}

/* Success / Error messages */
.stSuccess { background: rgba(16,185,129,0.15) !important; border: 1px solid rgba(16,185,129,0.3) !important; border-radius: 10px !important; }
.stError   { background: rgba(239,68,68,0.15)  !important; border: 1px solid rgba(239,68,68,0.3)  !important; border-radius: 10px !important; }

/* Expander */
.streamlit-expanderHeader {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: white !important;
}
.streamlit-expanderContent {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 0 0 10px 10px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 12px !important; overflow: hidden; }

/* Metrics */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
    padding: 16px !important;
}
[data-testid="stMetricValue"] { color: #a78bfa !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: rgba(255,255,255,0.6) !important; }

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Hero Banner ──────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🤖 AI Resume Screener</h1>
    <p>Upload resumes, paste a job description, and let AI rank your candidates instantly.</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 10px 0 20px 0;">
        <div style="font-size:2.5rem;">🤖</div>
        <div style="font-size:1.1rem; font-weight:700; color:white;">Resume Screener</div>
        <div style="font-size:0.75rem; color:rgba(255,255,255,0.4); margin-top:4px;">AI-Powered Hiring Tool</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div class="section-label">How to use</div>
    """, unsafe_allow_html=True)

    steps = [
        ("1", "Paste Job Description"),
        ("2", "Upload PDF / DOCX Resumes"),
        ("3", "Click Screen Resumes"),
        ("4", "View Rankings & Charts"),
        ("5", "Download CSV Report"),
    ]
    for num, text in steps:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:12px; padding:8px 0;">
            <div style="background:linear-gradient(135deg,#667eea,#764ba2);
                        color:white; border-radius:50%; width:24px; height:24px;
                        display:flex; align-items:center; justify-content:center;
                        font-size:0.75rem; font-weight:700; flex-shrink:0;">{num}</div>
            <div style="color:rgba(255,255,255,0.75); font-size:0.85rem;">{text}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-label">History</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("📂 View", use_container_width=True):
            st.session_state["show_history"] = True
    with col_b:
        if st.button("🗑️ Clear", use_container_width=True):
            clear_results()
            st.success("Cleared!")

    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; color:rgba(255,255,255,0.25); font-size:0.72rem; padding-top:8px;">
        Built with Python · Streamlit · scikit-learn
    </div>
    """, unsafe_allow_html=True)


# ── Input Section ─────────────────────────────────────────────
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="section-label">Step 1</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📝 Job Description</div>', unsafe_allow_html=True)
    jd_input = st.text_area(
        "Paste the full job description",
        height=280,
        placeholder="e.g. We are looking for a Python Developer with 2+ years of experience in Django, REST APIs, PostgreSQL, Docker...",
        label_visibility="collapsed"
    )
    if jd_input:
        word_count = len(jd_input.split())
        st.markdown(f'<div style="color:rgba(255,255,255,0.35); font-size:0.75rem; text-align:right;">{word_count} words</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="section-label">Step 2</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📁 Upload Resumes</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Upload resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    if uploaded_files:
        st.markdown(f"""
        <div style="margin-top:12px;">
        {"".join([f'<div style="background:rgba(102,126,234,0.15); border:1px solid rgba(102,126,234,0.3); border-radius:8px; padding:8px 14px; margin-bottom:6px; color:#a5b4fc; font-size:0.82rem;">📄 {f.name}</div>' for f in uploaded_files])}
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Screen Button ─────────────────────────────────────────────
btn_col = st.columns([1, 2, 1])[1]
with btn_col:
    screen_button = st.button("🔍  Screen Resumes", type="primary", use_container_width=True)


# ── Screening Logic ───────────────────────────────────────────
if screen_button:

    if not jd_input.strip():
        st.error("⚠️ Please enter a job description first.")
        st.stop()
    if not uploaded_files:
        st.error("⚠️ Please upload at least one resume.")
        st.stop()

    st.markdown("<br>", unsafe_allow_html=True)
    progress = st.progress(0, text="🔄 Initializing AI screening...")

    cleaned_jd = clean_text(jd_input)
    jd_skills  = extract_skills(jd_input)
    results    = []

    for i, resume_file in enumerate(uploaded_files):
        pct = int(((i + 1) / len(uploaded_files)) * 100)
        progress.progress(pct, text=f"🔄 Analyzing: {resume_file.name}")

        raw_text      = extract_text(resume_file)
        cleaned_res   = clean_text(raw_text)
        resume_skills = extract_skills(raw_text)
        score         = calculate_match_score(cleaned_res, cleaned_jd)
        matching      = get_matching_skills(resume_skills, jd_skills)
        missing       = get_missing_skills(resume_skills, jd_skills)

        save_result(resume_file.name, score, matching, missing)
        results.append({
            "resume_name": resume_file.name,
            "score": score,
            "matching_skills": matching,
            "missing_skills": missing,
            "raw_text": raw_text,
        })

    progress.empty()
    ranked = rank_resumes(results)

    # ── Summary Stats ──────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:linear-gradient(135deg,rgba(16,185,129,0.2),rgba(16,185,129,0.05));
                border:1px solid rgba(16,185,129,0.3); border-radius:14px;
                padding:16px 24px; color:#6ee7b7; font-weight:600; font-size:1rem; margin-bottom:24px;">
        ✅ Screening complete!
    </div>
    """, unsafe_allow_html=True)

    avg_score   = round(sum(r["score"] for r in ranked) / len(ranked), 1)
    strong_cnt  = sum(1 for r in ranked if r["score"] >= 70)
    partial_cnt = sum(1 for r in ranked if 40 <= r["score"] < 70)
    weak_cnt    = sum(1 for r in ranked if r["score"] < 40)

    s1, s2, s3, s4 = st.columns(4)
    for col, num, label in [
        (s1, len(ranked),   "Resumes Screened"),
        (s2, f"{avg_score}%", "Average Score"),
        (s3, strong_cnt,    "Strong Matches"),
        (s4, weak_cnt,      "Weak Matches"),
    ]:
        with col:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{num}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Ranked Cards ──────────────────────────────────────────
    st.markdown('<div class="section-label">Results</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🏆 Ranked Candidates</div>', unsafe_allow_html=True)

    for idx, result in enumerate(ranked):
        score = result["score"]

        if score >= 70:
            cls, label, bar_color = "strong", "Strong Match", "#10b981"
        elif score >= 40:
            cls, label, bar_color = "partial", "Partial Match", "#f59e0b"
        else:
            cls, label, bar_color = "weak",   "Weak Match",    "#ef4444"

        match_pills = "".join([
            f'<span class="skill-pill skill-match">{s}</span>'
            for s in result["matching_skills"]
        ]) or '<span style="color:rgba(255,255,255,0.3); font-size:0.8rem;">None found</span>'

        miss_pills = "".join([
            f'<span class="skill-pill skill-miss">{s}</span>'
            for s in result["missing_skills"]
        ]) or '<span style="color:rgba(255,255,255,0.3); font-size:0.8rem;">None missing</span>'

        st.markdown(f"""
        <div class="rank-card {cls}">
            <div class="rank-number">#{idx+1}</div>
            <div class="candidate-name">📄 {result['resume_name']}</div>
            <span class="score-badge {cls}">{score}% · {label}</span>
            <div class="score-bar-bg">
                <div class="score-bar-fill" style="width:{score}%; background:{bar_color};"></div>
            </div>
            <div style="display:flex; gap:32px; flex-wrap:wrap; margin-top:8px;">
                <div>
                    <div style="font-size:0.7rem; letter-spacing:1.5px; text-transform:uppercase;
                                color:#a78bfa; margin-bottom:8px;">✅ Matching Skills</div>
                    <div>{match_pills}</div>
                </div>
                <div>
                    <div style="font-size:0.7rem; letter-spacing:1.5px; text-transform:uppercase;
                                color:#f87171; margin-bottom:8px;">❌ Missing Skills</div>
                    <div>{miss_pills}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander(f"View extracted text — {result['resume_name']}"):
            preview = result["raw_text"][:1200] + "..." if len(result["raw_text"]) > 1200 else result["raw_text"]
            st.text_area("", value=preview, height=160, key=f"txt_{idx}", label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────
    st.markdown('<div class="section-label">Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Visual Analysis</div>', unsafe_allow_html=True)

    summary_df = pd.DataFrame([{
        "Resume": r["resume_name"].replace(".pdf","").replace(".docx",""),
        "Score": r["score"],
        "Matching": len(r["matching_skills"]),
        "Missing":  len(r["missing_skills"]),
    } for r in ranked])

    chart1, chart2 = st.columns(2, gap="large")

    # Bar chart
    with chart1:
        bar_fig = px.bar(
            summary_df, x="Resume", y="Score",
            color="Score",
            color_continuous_scale=[[0,"#ef4444"],[0.4,"#f59e0b"],[0.7,"#10b981"],[1,"#06d6a0"]],
            text="Score",
            title="Match Score per Candidate"
        )
        bar_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", marker_line_width=0)
        bar_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.03)",
            font_color="rgba(255,255,255,0.8)",
            title_font_size=14,
            coloraxis_showscale=False,
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", range=[0, 110]),
            margin=dict(t=40, b=20, l=0, r=0)
        )
        st.plotly_chart(bar_fig, use_container_width=True)

    # Donut chart
    with chart2:
        def cat(s):
            if s >= 70:  return "Strong ≥70%"
            if s >= 40:  return "Partial 40–69%"
            return "Weak <40%"

        summary_df["Category"] = summary_df["Score"].apply(cat)
        pie_fig = px.pie(
            summary_df, names="Category",
            title="Candidate Distribution",
            color="Category",
            color_discrete_map={
                "Strong ≥70%":    "#10b981",
                "Partial 40–69%": "#f59e0b",
                "Weak <40%":      "#ef4444"
            },
            hole=0.55
        )
        pie_fig.update_traces(
            textposition="outside",
            textfont_color="rgba(255,255,255,0.8)",
        )
        pie_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="rgba(255,255,255,0.8)",
            title_font_size=14,
            legend=dict(font_color="rgba(255,255,255,0.7)"),
            margin=dict(t=40, b=20, l=0, r=0)
        )
        st.plotly_chart(pie_fig, use_container_width=True)

    # Skills comparison bar
    if len(ranked) > 1:
        skill_fig = px.bar(
            summary_df,
            x="Resume",
            y=["Matching", "Missing"],
            barmode="group",
            title="Matching vs Missing Skills",
            color_discrete_map={"Matching": "#10b981", "Missing": "#ef4444"}
        )
        skill_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.03)",
            font_color="rgba(255,255,255,0.8)",
            title_font_size=14,
            legend=dict(font_color="rgba(255,255,255,0.7)"),
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            margin=dict(t=40, b=20, l=0, r=0)
        )
        st.plotly_chart(skill_fig, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Download ──────────────────────────────────────────────
    st.markdown('<div class="section-title">⬇️ Download Report</div>', unsafe_allow_html=True)

    dl_df = pd.DataFrame([{
        "Rank": i + 1,
        "Resume": r["resume_name"],
        "Score (%)": r["score"],
        "Matching Skills": ", ".join(r["matching_skills"]),
        "Missing Skills":  ", ".join(r["missing_skills"]),
    } for i, r in enumerate(ranked)])

    csv_bytes = dl_df.to_csv(index=False).encode("utf-8")

    dl_col = st.columns([1, 2, 1])[1]
    with dl_col:
        st.download_button(
            "📥  Download Results as CSV",
            data=csv_bytes,
            file_name="screening_results.csv",
            mime="text/csv",
            use_container_width=True
        )


# ── History Section ───────────────────────────────────────────
if st.session_state.get("show_history"):
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🗂️ Screening History</div>', unsafe_allow_html=True)
    hist = get_all_results()
    if hist.empty:
        st.info("No past results found.")
    else:
        st.dataframe(hist, use_container_width=True)
    st.session_state["show_history"] = False
