"""
streamlit_app.py
-----------------
Healthcare Clinic Support Assistant — Streamlit web interface.

Run with:
    streamlit run streamlit_app.py
"""

import os
import uuid

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent_graph import ClinicAssistant  # noqa: E402

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MediCare Clinic — AI Support Assistant",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom styling — teal / medical-blue palette
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --primary: #0f766e;        /* deep teal */
        --primary-light: #14b8a6;
        --accent: #0369a1;         /* medical blue */
        --accent-light: #38bdf8;
        --bg-soft: #f0fdfa;
        --text-dark: #0f172a;
        --muted: #64748b;
    }

    .stApp {
        background: linear-gradient(180deg, #f0fdfa 0%, #ffffff 30%);
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ---------------- Hero header ---------------- */
    .clinic-header {
        background: linear-gradient(120deg, var(--primary) 0%, var(--accent) 100%);
        padding: 2.4rem 1.75rem 2rem 1.75rem;
        border-radius: 20px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(15, 118, 110, 0.28);
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .clinic-header::before {
        content: "";
        position: absolute;
        top: -40%;
        right: -10%;
        width: 260px;
        height: 260px;
        background: rgba(255,255,255,0.08);
        border-radius: 50%;
    }
    .clinic-header h1 {
        color: #ffffff;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .clinic-header .tagline {
        color: #d1fae5;
        font-size: 0.95rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 0.4rem;
    }
    .clinic-header p {
        color: #e0fdfa;
        font-size: 1.02rem;
        margin-top: 0.6rem;
        max-width: 580px;
        margin-left: auto;
        margin-right: auto;
        line-height: 1.55;
    }
    .clinic-badges {
        display: flex;
        justify-content: center;
        gap: 0.5rem;
        margin-top: 1.1rem;
        flex-wrap: wrap;
    }
    .clinic-badge {
        background: rgba(255,255,255,0.18);
        color: #ffffff;
        padding: 0.32rem 0.9rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        border: 1px solid rgba(255,255,255,0.35);
        backdrop-filter: blur(4px);
    }

    /* ---------------- Info banner ---------------- */
    .grounded-banner {
        background: #ecfeff;
        border: 1px solid #a5f3fc;
        color: #155e75;
        border-radius: 12px;
        padding: 0.7rem 1rem;
        font-size: 0.85rem;
        margin-bottom: 1.2rem;
        text-align: center;
        font-weight: 500;
    }

    /* ---------------- Sidebar ---------------- */
    section[data-testid="stSidebar"] {
        background: #f8fafc;
        border-right: 1px solid #e2e8f0;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: var(--primary);
    }
    .sidebar-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.9rem;
    }
    .sidebar-card h4 {
        margin: 0 0 0.4rem 0;
        color: var(--primary);
        font-size: 0.9rem;
    }
    .sidebar-card p, .sidebar-card li {
        color: var(--muted);
        font-size: 0.82rem;
        line-height: 1.5;
        margin: 0;
    }
    .feature-pill {
        display: inline-block;
        background: var(--bg-soft);
        color: var(--primary);
        border: 1px solid #99f6e4;
        border-radius: 8px;
        padding: 0.2rem 0.6rem;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 0.15rem 0.2rem 0.15rem 0;
    }

    /* ---------------- Chat bubbles ---------------- */
    div[data-testid="stChatMessage"] {
        border-radius: 16px;
        padding: 0.3rem 0.6rem;
        margin-bottom: 0.6rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* ---------------- Buttons ---------------- */
    .stButton > button {
        background: var(--primary);
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
        width: 100%;
    }
    .stButton > button:hover {
        background: var(--accent);
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 4px 10px rgba(3, 105, 161, 0.25);
    }

    /* ---------------- Chat input ---------------- */
    div[data-testid="stChatInput"] textarea {
        border-radius: 12px !important;
    }

    /* ---------------- Footer ---------------- */
    .clinic-footer {
        text-align: center;
        color: var(--muted);
        font-size: 0.82rem;
        padding: 1.75rem 1rem 1rem 1rem;
        margin-top: 2.5rem;
        border-top: 1px solid #e2e8f0;
    }
    .clinic-footer .disclaimer {
        background: #fff7ed;
        border: 1px solid #fed7aa;
        color: #9a3412;
        border-radius: 10px;
        padding: 0.65rem 1rem;
        margin-bottom: 1rem;
        font-size: 0.8rem;
        display: inline-block;
        font-weight: 500;
    }
    .clinic-footer .stack-line {
        color: var(--muted);
        font-size: 0.78rem;
        margin-top: 0.3rem;
    }
    .clinic-footer .stack-line b {
        color: var(--primary);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Hero header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="clinic-header">
        <div class="tagline">AI-Powered Patient Support</div>
        <h1>🏥 MediCare Clinic Assistant</h1>
        <p>Get instant, accurate answers about appointments, doctor availability,
        fees, lab tests, medicine refills, emergencies, and clinic timings —
        grounded entirely in official clinic policy documents.</p>
        <div class="clinic-badges">
            <span class="clinic-badge">📅 Appointments</span>
            <span class="clinic-badge">🩺 Doctor Availability</span>
            <span class="clinic-badge">💊 Medicine Refills</span>
            <span class="clinic-badge">🧪 Lab Reports</span>
            <span class="clinic-badge">🚑 Emergencies</span>
            <span class="clinic-badge">💳 Fees</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="grounded-banner">
        🔒 Every answer is retrieved from verified clinic documents via RAG —
        no guessing, no hallucinated policies.
    </div>
    """,
    unsafe_allow_html=True,
)

if not os.environ.get("GROQ_API_KEY"):
    st.error(
        "GROQ_API_KEY is not set. Create a `.env` file with "
        "`GROQ_API_KEY=your_key_here` (see .env.example) and restart the app."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Session state setup
# ---------------------------------------------------------------------------
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "assistant" not in st.session_state:
    with st.spinner("Loading clinic knowledge base..."):
        st.session_state.assistant = ClinicAssistant(thread_id=st.session_state.thread_id)

if "chat_display" not in st.session_state:
    st.session_state.chat_display = []  # [(role, text), ...] for rendering

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🏥 MediCare Assistant")

    st.markdown(
        """
        <div class="sidebar-card">
            <h4>ℹ️ About</h4>
            <p>This assistant answers <b>only</b> from the clinic's own policy
            documents using Retrieval-Augmented Generation (RAG). It never
            invents clinic information, and it never gives medical diagnosis
            or treatment advice.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-card">
            <h4>⚙️ How it works</h4>
            <span class="feature-pill">RAG Retrieval</span>
            <span class="feature-pill">LangGraph Agent</span>
            <span class="feature-pill">Tool Calling</span>
            <span class="feature-pill">Conversation Memory</span>
            <span class="feature-pill">Safety Guardrails</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 💡 Try asking")
    sample_questions = [
        "What are the clinic timings on Friday?",
        "How much does a specialist consultation cost?",
        "What is the medicine refill policy?",
        "How do I collect my lab report?",
    ]
    for q in sample_questions:
        if st.button(q, key=f"sample_{q}", use_container_width=True):
            st.session_state.pending_question = q

    st.markdown("### 💬 Session")
    if st.button("🔄 Start a new conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.assistant = ClinicAssistant(thread_id=st.session_state.thread_id)
        st.session_state.chat_display = []
        st.session_state.pending_question = None
        st.rerun()

    st.divider()
    st.caption(f"Session ID: `{st.session_state.thread_id[:8]}`")
    st.caption("Powered by LangGraph + Groq")

# ---------------------------------------------------------------------------
# Render chat history
# ---------------------------------------------------------------------------
if not st.session_state.chat_display:
    st.info(
        '👋 **Welcome!** Ask me anything about the clinic — try '
        '*"What are your Monday timings?"* or use the sample questions '
        'in the sidebar.'
    )

for role, text in st.session_state.chat_display:
    avatar = "🧑" if role == "user" else "🏥"
    with st.chat_message(role, avatar=avatar):
        st.markdown(text)


def handle_question(question: str):
    st.session_state.chat_display.append(("user", question))
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🏥"):
        with st.spinner("Checking clinic documents..."):
            answer = st.session_state.assistant.ask(question)
        st.markdown(answer)

    st.session_state.chat_display.append(("assistant", answer))


# Handle a sample-question click from the sidebar
if st.session_state.pending_question:
    handle_question(st.session_state.pending_question)
    st.session_state.pending_question = None

# ---------------------------------------------------------------------------
# Chat input
# ---------------------------------------------------------------------------
user_question = st.chat_input("Type your question here...")
if user_question:
    handle_question(user_question)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="clinic-footer">
        <div class="disclaimer">
            ⚠️ This assistant does not provide medical diagnosis or treatment
            advice. For emergencies, contact the clinic or local emergency
            services directly.
        </div>
        <div>© 2026 MediCare Clinic Support Assistant</div>
        <div class="stack-line">
            Built with <b>Streamlit</b> · <b>LangGraph</b> · <b>LangChain</b> ·
            <b>ChromaDB</b> · <b>Groq</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)