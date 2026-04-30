import streamlit as st
import random
import time

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LungAI Detection System",
    page_icon="🫁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Root palette (dark theme matching screenshot) ── */
:root {
    --bg-primary:   #0d1117;
    --bg-sidebar:   #111820;
    --bg-card:      #161d27;
    --bg-card2:     #1a2233;
    --border:       #1e2d3d;
    --text-primary: #e6edf3;
    --text-muted:   #7d8fa1;
    --accent-blue:  #58a6ff;
    --accent-green: #3fb950;
    --accent-red:   #f85149;
    --accent-orange:#d29922;
    --accent-teal:  #39d353;
    --pill-green-bg:#1a3a2a;
    --pill-green-fg:#3fb950;
}

/* ── Reset Streamlit chrome ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: var(--bg-primary); color: var(--text-primary); }

/* ── Hide default Streamlit header/footer ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label { color: var(--text-primary); }

/* ── Custom card ── */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px;
    margin-bottom: 14px;
}
.card-sm { padding: 12px 16px; }

/* ── Metric pill ── */
.metric-pill {
    display: inline-block;
    background: var(--bg-card2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 16px;
    text-align: center;
    width: 100%;
}
.metric-pill .label { font-size: 11px; color: var(--text-muted); margin-bottom: 4px; }
.metric-pill .value-blue { font-size: 24px; font-weight: 700; color: var(--accent-blue); }
.metric-pill .value-red  { font-size: 24px; font-weight: 700; color: var(--accent-red); }
.metric-pill .value-teal { font-size: 24px; font-weight: 700; color: var(--accent-teal); }
.metric-pill .sub  { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

/* ── Detection badge ── */
.badge-red {
    background: #3a1a1a; border: 1px solid var(--accent-red);
    color: var(--accent-red); border-radius: 20px;
    padding: 4px 14px; font-size: 13px; font-weight: 600;
    display: inline-block; margin-bottom: 10px;
}

/* ── Progress bar override ── */
.stProgress > div > div > div > div { background-color: var(--accent-blue) !important; }

/* ── Nav item ── */
.nav-item {
    display: flex; align-items: center; gap: 8px;
    padding: 8px 12px; border-radius: 6px;
    color: var(--text-muted); font-size: 14px; cursor: pointer;
    margin-bottom: 2px;
}
.nav-item.active {
    background: #1c2d3f; color: var(--accent-blue);
}
.nav-item .dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }

/* ── Section label ── */
.sec-label {
    font-size: 11px; font-weight: 600; letter-spacing: 0.08em;
    color: var(--text-muted); text-transform: uppercase;
    margin: 16px 0 6px;
}

/* ── Chat bubbles ── */
.chat-wrap { max-height: 340px; overflow-y: auto; }
.bubble-assistant {
    background: var(--bg-card2); border-radius: 8px;
    padding: 10px 14px; margin-bottom: 8px;
    font-size: 13px; color: var(--text-primary); line-height: 1.5;
}
.bubble-user {
    background: #1e3a5f; border-radius: 8px;
    padding: 10px 14px; margin-bottom: 8px;
    font-size: 13px; color: var(--text-primary); line-height: 1.5;
    text-align: right;
}
.chat-name { font-size: 12px; font-weight: 600; color: var(--accent-green); margin-bottom: 4px; }

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    background: var(--bg-card2) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 10px !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--bg-card2);
    border: 1px solid var(--border);
    color: var(--text-primary);
    border-radius: 6px;
    font-size: 13px;
    padding: 6px 14px;
}
.stButton > button:hover {
    border-color: var(--accent-blue);
    color: var(--accent-blue);
}

/* ── Input box ── */
.stTextInput > div > div > input {
    background: var(--bg-card2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: 8px !important;
    font-size: 13px !important;
}

/* ── Top bar ── */
.top-bar {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 20px;
}
.top-bar-title { font-size: 18px; font-weight: 600; color: var(--text-primary); }
.model-pill {
    background: var(--pill-green-bg); border: 1px solid var(--pill-green-fg);
    color: var(--pill-green-fg); border-radius: 20px;
    padding: 3px 12px; font-size: 12px; font-weight: 600;
    display: inline-flex; align-items: center; gap: 5px;
}
.avatar {
    background: var(--accent-blue); color: #fff;
    border-radius: 50%; width: 32px; height: 32px;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700;
}

/* ── Lung SVG icon ── */
.lung-icon { text-align: center; padding: 20px 0 10px; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg-card); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ── Session state ────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "text": "Hello Doctor! Upload a chest X-ray and I'll help you interpret the results."},
        {"role": "user",      "text": "What does Pneumonia look like on an X-ray?"},
        {"role": "assistant", "text": "Pneumonia appears as white cloudy patches (infiltrates) in one or both lungs. The red heatmap region shows where the model detected abnormality."},
        {"role": "user",      "text": "What is the severity?"},
    ]
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False
if "page" not in st.session_state:
    st.session_state.page = "Scan Analysis"

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:10px 4px 20px;">
        <div style="font-size:28px;">🫁</div>
        <div>
            <div style="font-size:16px;font-weight:700;color:#e6edf3;">LungAI</div>
            <div style="font-size:11px;color:#7d8fa1;">Detection System</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sec-label">MAIN</div>', unsafe_allow_html=True)

    pages = ["Scan Analysis", "History", "Reports"]
    for p in pages:
        active = "active" if st.session_state.page == p else ""
        if st.button(p, key=f"nav_{p}", use_container_width=True):
            st.session_state.page = p
            st.rerun()

    st.markdown('<div class="sec-label">INSIGHTS</div>', unsafe_allow_html=True)

    insights = ["Statistics", "Dataset Info", "Model Info"]
    for ins in insights:
        if st.button(ins, key=f"nav_{ins}", use_container_width=True):
            st.session_state.page = ins
            st.rerun()

    st.markdown("""
    <div style="position:absolute;bottom:16px;left:16px;right:16px;
                font-size:11px;color:#7d8fa1;border-top:1px solid #1e2d3d;
                padding-top:10px;">
        v1.0 · DenseNet-121 · 92.4% AUC
    </div>
    """, unsafe_allow_html=True)

# ── MAIN AREA ─────────────────────────────────────────────────────────────────
# Top bar
st.markdown("""
<div class="top-bar">
    <div class="top-bar-title">Scan Analysis — Upload X-ray</div>
    <div style="display:flex;align-items:center;gap:10px;">
        <div class="model-pill">&#x25CF; Model Ready</div>
        <div class="avatar">DR</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Two-column layout: Analysis | Chat
col_main, col_chat = st.columns([3, 2], gap="medium")

# ── LEFT: Analysis column ─────────────────────────────────────────────────────
with col_main:
    # AI Engine card
    st.markdown("""
    <div class="card" style="text-align:center;">
        <div style="font-size:11px;letter-spacing:0.1em;color:#7d8fa1;font-weight:600;margin-bottom:12px;">
            REAL-TIME AI ANALYSIS ENGINE
        </div>
        <svg viewBox="0 0 160 130" width="140" xmlns="http://www.w3.org/2000/svg" style="margin:0 auto;">
          <!-- left lobe -->
          <path d="M80 30 C50 30 25 50 25 80 C25 110 50 125 65 120 C70 118 75 110 78 95 L80 65 Z"
                fill="none" stroke="#58a6ff" stroke-width="2.5" stroke-linejoin="round"/>
          <!-- right lobe -->
          <path d="M80 30 C110 30 135 50 135 80 C135 110 110 125 95 120 C90 118 85 110 82 95 L80 65 Z"
                fill="none" stroke="#58a6ff" stroke-width="2.5" stroke-linejoin="round"/>
          <!-- trachea -->
          <line x1="80" y1="10" x2="80" y2="35" stroke="#58a6ff" stroke-width="3" stroke-linecap="round"/>
          <line x1="60" y1="35" x2="100" y2="35" stroke="#58a6ff" stroke-width="2.5" stroke-linecap="round"/>
          <!-- shimmer dots -->
          <circle cx="55" cy="75" r="3" fill="#58a6ff" opacity="0.5"/>
          <circle cx="105" cy="75" r="3" fill="#58a6ff" opacity="0.5"/>
          <circle cx="80" cy="55" r="2" fill="#58a6ff" opacity="0.3"/>
        </svg>
        <div style="font-size:12px;color:#7d8fa1;margin-top:8px;">
            Detects Pneumonia · COVID-19 · TB · Lung Cancer · Pleural Effusion
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Upload card
    st.markdown('<div class="card card-sm">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your chest X-ray here or browse files",
        type=["jpg", "jpeg", "png", "dcm"],
        label_visibility="visible",
        help="Supports JPEG, PNG, DICOM · Max 10MB"
    )
    st.markdown('<div style="font-size:11px;color:#7d8fa1;margin-top:4px;text-align:center;">Supports JPEG, PNG, DICOM · Max 10MB</div>', unsafe_allow_html=True)

    bc1, bc2 = st.columns(2)
    with bc1:
        if st.button("📋  Ctrl+V to paste", use_container_width=True):
            pass
    with bc2:
        if st.button("🫁  Use sample X-ray", use_container_width=True):
            st.session_state.analyzed = True
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # Auto-analyze on upload
    if uploaded_file and not st.session_state.analyzed:
        with st.spinner("Analyzing scan with DenseNet-121…"):
            time.sleep(2)
        st.session_state.analyzed = True
        st.rerun()

    # Results
    if st.session_state.analyzed:
        # Metrics row
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("""
            <div class="metric-pill">
                <div class="label">Confidence</div>
                <div class="value-blue">94.2%</div>
                <div class="sub">DenseNet-121</div>
            </div>""", unsafe_allow_html=True)
        with m2:
            st.markdown("""
            <div class="metric-pill">
                <div class="label">Disease Detected</div>
                <div class="value-red">Pneumonia</div>
                <div class="sub">Severity: Moderate</div>
            </div>""", unsafe_allow_html=True)
        with m3:
            st.markdown("""
            <div class="metric-pill">
                <div class="label">AUC Score</div>
                <div class="value-teal">0.924</div>
                <div class="sub">Validation set</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # Heatmap + detection
        hc1, hc2 = st.columns([1, 2])
        with hc1:
            st.markdown("""
            <div class="card" style="text-align:center;padding:14px 10px;">
                <svg viewBox="0 0 100 100" width="110" xmlns="http://www.w3.org/2000/svg">
                  <rect width="100" height="100" rx="8" fill="#0d1117"/>
                  <!-- lung silhouette -->
                  <ellipse cx="35" cy="60" rx="20" ry="28" fill="#1a3a5f" opacity="0.7"/>
                  <ellipse cx="65" cy="60" rx="20" ry="28" fill="#1a3a5f" opacity="0.7"/>
                  <!-- heatmap blob -->
                  <ellipse cx="38" cy="68" rx="13" ry="10" fill="#f85149" opacity="0.7"/>
                  <ellipse cx="38" cy="68" rx="7" ry="5" fill="#ff6b6b" opacity="0.5"/>
                  <circle cx="38" cy="68" r="3" fill="#ffaaaa" opacity="0.6"/>
                </svg>
                <div style="font-size:10px;color:#7d8fa1;margin-top:4px;">Grad-CAM heatmap</div>
            </div>""", unsafe_allow_html=True)
        with hc2:
            st.markdown("""
            <div class="card">
                <div class="badge-red">⚠ Pneumonia detected</div>
            """, unsafe_allow_html=True)

            diseases = {"Pneumonia": 94, "COVID-19": 12, "Normal": 4}
            colors   = {"Pneumonia": "#f85149", "COVID-19": "#d29922", "Normal": "#3fb950"}

            for disease, pct in diseases.items():
                col_d, col_p = st.columns([3, 1])
                with col_d:
                    st.markdown(f"<div style='font-size:13px;color:#e6edf3;margin-bottom:2px;'>{disease}</div>", unsafe_allow_html=True)
                    st.markdown(f"""
                    <div style="background:#1e2d3d;border-radius:4px;height:6px;margin-bottom:8px;">
                        <div style="width:{pct}%;background:{colors[disease]};border-radius:4px;height:6px;"></div>
                    </div>""", unsafe_allow_html=True)
                with col_p:
                    st.markdown(f"<div style='font-size:13px;color:{colors[disease]};text-align:right;margin-top:0px;'>{pct}%</div>", unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

# ── RIGHT: Chat column ────────────────────────────────────────────────────────
with col_chat:
    st.markdown("""
    <div class="card" style="min-height:520px;display:flex;flex-direction:column;">
        <div style="font-size:14px;font-weight:600;color:#e6edf3;margin-bottom:14px;">
            ● AI Assistant
        </div>
    """, unsafe_allow_html=True)

    # Chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            st.markdown(f'<div class="bubble-assistant">{msg["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-user">{msg["text"]}</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Input
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    inp_col, btn_col = st.columns([5, 1])
    with inp_col:
        user_input = st.text_input(
            "", placeholder="Ask about your scan…",
            label_visibility="collapsed", key="chat_input"
        )
    with btn_col:
        send = st.button("➤", use_container_width=True)

    if send and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "text": user_input.strip()})
        # Simple rule-based demo replies
        q = user_input.lower()
        if "severity" in q:
            reply = "Based on the Grad-CAM heatmap and 94.2% confidence, this case shows **moderate severity** Pneumonia affecting the lower left lobe. Immediate clinical review is recommended."
        elif "covid" in q:
            reply = "COVID-19 probability is 12%, which is relatively low. The opacities pattern is more consistent with bacterial Pneumonia than COVID-19 ground-glass opacities."
        elif "treatment" in q or "next" in q:
            reply = "Recommend: (1) Confirm with sputum culture, (2) Consider broad-spectrum antibiotics, (3) Follow-up X-ray in 48 hrs, (4) Consult pulmonologist if no improvement."
        else:
            reply = "I've analysed the scan. The highlighted region in the left lower lobe indicates consolidation consistent with Pneumonia. Confidence score: 94.2%."
        st.session_state.chat_history.append({"role": "assistant", "text": reply})
        st.rerun()