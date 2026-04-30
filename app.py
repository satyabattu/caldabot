"""
app.py - CaldaBot Streamlit UI - FINAL VERSION
"""
import streamlit as st
import os
from rag_pipeline import CaldaBotRAG

st.set_page_config(
    page_title="CaldaBot – Business Operations Assistant",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed"
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "started" not in st.session_state:
    st.session_state.started = False
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'DM Sans', sans-serif !important;
    background: #ffffff !important;
    color: #111827 !important;
}

#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stSidebar"] { display: none !important; }

/* CENTERED LAYOUT - layout="centered" handles this */
.block-container {
    padding-top: 72px !important;
    padding-bottom: 100px !important;
    max-width: 740px !important;
}

/* NAV */
.topnav {
    position: fixed; top: 0; left: 0; right: 0; z-index: 999;
    background: rgba(255,255,255,0.96);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid #f3f4f6;
    height: 52px;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 2.5rem;
}
.nav-logo {
    font-size: 0.88rem; font-weight: 600; color: #111827;
    display: flex; align-items: center; gap: 0.45rem;
}
.nav-dot { width: 6px; height: 6px; background: #2563eb; border-radius: 50%; display:inline-block; }
.nav-right { font-size: 0.68rem; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #9ca3af; }

/* HERO */
.hero { padding: 2.5rem 0 1.8rem; }
.eyebrow {
    font-size: 0.68rem; font-weight: 600; letter-spacing: 0.16em;
    text-transform: uppercase; color: #2563eb;
    display: flex; align-items: center; gap: 0.4rem; margin-bottom: 1rem;
}
.eyebrow::before { content:''; width:5px; height:5px; background:#2563eb; border-radius:50%; display:inline-block; }
.h1 {
    font-family: 'Instrument Serif', Georgia, serif;
    font-size: 3.4rem; font-weight: 400; line-height: 1.08;
    letter-spacing: -0.025em; color: #0a0a0a; margin-bottom: 0.85rem;
}
.h1-blue { font-style: italic; color: #2563eb; }
.sub { font-size: 0.95rem; color: #6b7280; line-height: 1.65; margin-bottom: 0; max-width: 420px; }

/* SECTION */
.section-header { margin: 2.5rem 0 0.9rem; }
.section-label { font-size: 0.68rem; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: #9ca3af; margin-bottom: 0.25rem; }
.section-hint { font-size: 0.82rem; color: #d1d5db; }

/* FOOTER */
.page-footer { margin-top: 2.5rem; padding-top: 1.2rem; border-top: 1px solid #f3f4f6; font-size: 0.7rem; color: #d1d5db; line-height: 1.7; }

/* CARD BUTTONS - no HTML overlay, pure Streamlit styled */
.stButton > button {
    width: 100% !important;
    min-height: 108px !important;
    background: #fafafa !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 10px !important;
    padding: 1.15rem 1.25rem !important;
    text-align: left !important;
    cursor: pointer !important;
    font-family: 'DM Sans', sans-serif !important;
    white-space: normal !important;
    line-height: 1.5 !important;
    color: #111827 !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    transition: all 0.15s ease !important;
    display: block !important;
    margin-bottom: 0 !important;
}
.stButton > button:hover {
    border-color: #2563eb !important;
    background: #ffffff !important;
    box-shadow: 0 4px 20px rgba(37,99,235,0.1) !important;
    transform: translateY(-1px) !important;
    color: #111827 !important;
}

/* BACK BUTTON - override to look different */
.back-btn > .stButton > button {
    min-height: unset !important;
    width: auto !important;
    background: #f9fafb !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 7px !important;
    padding: 0.28rem 0.85rem !important;
    font-size: 0.82rem !important;
    color: #6b7280 !important;
    font-weight: 400 !important;
    margin-bottom: 1.5rem !important;
    transform: none !important;
    box-shadow: none !important;
}
.back-btn > .stButton > button:hover {
    border-color: #2563eb !important;
    color: #2563eb !important;
    background: #eff6ff !important;
    transform: none !important;
    box-shadow: none !important;
}

/* CHAT MESSAGES */
.stChatMessage {
    background: #fafafa !important; border: 1px solid #f3f4f6 !important;
    border-radius: 10px !important; padding: 1rem 1.2rem !important;
    margin-bottom: 0.55rem !important; box-shadow: none !important;
}
[data-testid="stChatMessageContent"] p {
    font-size: 0.94rem !important; line-height: 1.78 !important;
    color: #1f2937 !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stChatMessageContent"] li { color: #374151 !important; font-size: 0.92rem !important; line-height: 1.7 !important; }
[data-testid="stChatMessageContent"] strong { color: #111827 !important; font-weight: 600 !important; }

/* STICKY INPUT */
[data-testid="stBottom"] {
    background: rgba(255,255,255,0.97) !important;
    border-top: 1px solid #f3f4f6 !important;
    backdrop-filter: blur(12px) !important;
}
[data-testid="stChatInput"] {
    background: #fff !important; border: 1.5px solid #e5e7eb !important;
    border-radius: 10px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37,99,235,0.08) !important;
}
[data-testid="stChatInput"] textarea {
    background: #fff !important; color: #111827 !important;
    font-family: 'DM Sans', sans-serif !important; font-size: 0.94rem !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #9ca3af !important; }

/* EXPANDER */
[data-testid="stExpander"] { background: #f9fafb !important; border: 1px solid #f3f4f6 !important; border-radius: 8px !important; margin-top: 0.4rem !important; }
[data-testid="stExpanderDetails"] p, [data-testid="stExpanderDetails"] span { color: #6b7280 !important; font-size: 0.82rem !important; }

hr { border-color: #f3f4f6 !important; }

/* column gap */
[data-testid="stHorizontalBlock"] { gap: 0.7rem !important; }
[data-testid="column"] { padding: 0 !important; }
</style>

<div class="topnav">
    <div class="nav-logo"><span class="nav-dot"></span>&nbsp;caldabot</div>
    <div class="nav-right">Startup Operations</div>
</div>
""", unsafe_allow_html=True)

# API Key
api_key = os.environ.get("ANTHROPIC_API_KEY")
if not api_key:
    st.error("ANTHROPIC_API_KEY not set. Run: set ANTHROPIC_API_KEY=your_key")
    st.stop()

@st.cache_resource(show_spinner="Loading CaldaBot...")
def load_pipeline():
    return CaldaBotRAG()
rag = load_pipeline()

# Handle pending card click
if st.session_state.pending_query:
    query = st.session_state.pending_query
    st.session_state.pending_query = None
    st.session_state.started = True
    st.session_state.messages.append({"role": "user", "content": query})
    with st.spinner("Searching knowledge base..."):
        result = rag.answer(query)
    st.session_state.messages.append({
        "role": "assistant", "content": result["answer"],
        "sources": result.get("sources", []), "fallback": result.get("fallback", False)
    })

cards = [
    ("Hiring",      "Draft an interview process for our first senior engineer hire.",       "Job description · Scorecard · Comp bands"),
    ("Compliance",  "What's the difference between a contractor and a full-time employee?", "Classification · Tax · IP · GDPR"),
    ("Workflow",    "Build me a weekly operating cadence for a 10-person startup.",         "Meetings · Reviews · Async rituals"),
    ("Onboarding",  "Generate a 30-60-90 day onboarding plan for a new hire.",              "Checklists · Goals · Milestones"),
]

# ── HOME ──────────────────────────────────────────────────────────────────────
if not st.session_state.started:

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">Startup Operations Bot</div>
        <div class="h1">Rethinking how<br><span class="h1-blue">work works.</span></div>
        <div class="sub">Your on-demand chief of staff for hiring,<br>compliance, and workflows.</div>
    </div>
    <div class="section-header">
        <div class="section-label">Playbooks</div>
        <div class="section-hint">Start with a proven workflow</div>
    </div>
    """, unsafe_allow_html=True)

    # Real 2x2 card grid - no overlay tricks
    row1 = st.columns(2)
    row2 = st.columns(2)

    for i, (cat, q, tags) in enumerate(cards):
        col = row1[i] if i < 2 else row2[i - 2]
        with col:
            label = f"**{cat}**\n\n{q}\n\n_{tags}_"
            if st.button(label, key=f"card_{i}"):
                st.session_state.pending_query = q
                st.rerun()

    st.markdown("""
    <div class="page-footer">
        CaldaBot runs on Claude Sonnet &nbsp;·&nbsp; Answers are informational — not legal or financial advice.<br>
        Built by <strong>Satya Pushyami Battu</strong> &nbsp;·&nbsp; Calder AI/ML Internship Assessment
    </div>
    """, unsafe_allow_html=True)

# ── CHAT ──────────────────────────────────────────────────────────────────────
else:
    st.markdown('<div class="back-btn">', unsafe_allow_html=True)
    if st.button("← New chat", key="back"):
        st.session_state.messages = []
        st.session_state.started = False
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources") and not msg.get("fallback"):
                with st.expander("View sources", expanded=False):
                    for i, src in enumerate(msg["sources"], 1):
                        st.markdown(f"**Source {i}:**")
                        st.caption(src)
                        if i < len(msg["sources"]):
                            st.divider()

# ── CHAT INPUT ────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask CaldaBot about hiring, compliance, or workflows..."):
    st.session_state.started = True
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Searching and generating..."):
            result = rag.answer(prompt)
        st.markdown(result["answer"])
        if result.get("sources") and not result.get("fallback"):
            with st.expander("View sources", expanded=False):
                for i, src in enumerate(result["sources"], 1):
                    st.markdown(f"**Source {i}:**")
                    st.caption(src)
                    if i < len(result["sources"]):
                        st.divider()
    st.session_state.messages.append({
        "role": "assistant", "content": result["answer"],
        "sources": result.get("sources", []), "fallback": result.get("fallback", False)
    })
