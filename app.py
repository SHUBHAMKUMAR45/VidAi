import streamlit as st
import time
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, load_rag_chain, ask_question

load_dotenv()

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="vid.ai — Meeting Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Fira+Code:wght@300;400;500&display=swap');

:root {
    --bg: #08090d;
    --s1: #0f1017;
    --s2: #15161f;
    --s3: #1c1d2a;
    --border: #252638;
    --border2: #30324a;
    --acc: #e8c547;
    --acc2: #4fd1c5;
    --acc3: #f97316;
    --text: #dddee8;
    --muted: #6b6d85;
    --dim: #42445a;
    --r: 10px;
}

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

.stApp { background: var(--bg) !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--s1) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Headings ── */
h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
}

/* ── Hero ── */
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.8rem, 4vw, 2.8rem);
    font-weight: 700;
    color: var(--text);
    line-height: 1.15;
}
.hero-title span { color: var(--acc); }
.hero-sub {
    font-family: 'Fira Code', monospace;
    font-size: 0.72rem;
    color: var(--muted);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-top: 0.4rem;
}

/* ── Cards ── */
.card {
    background: var(--s1);
    border: 1px solid var(--border);
    border-radius: var(--r);
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
    margin-bottom: 0.25rem;
    transition: border-color 0.2s;
}
.card:hover { border-color: var(--border2); }
.card-accent {
    position: absolute;
    left: 0; top: 0;
    width: 3px; height: 100%;
    background: linear-gradient(180deg, var(--acc), transparent);
}
.card-accent.cyan  { background: linear-gradient(180deg, var(--acc2), transparent); }
.card-accent.orange{ background: linear-gradient(180deg, var(--acc3), transparent); }
.card-title-txt {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.card-body {
    font-size: 0.87rem;
    line-height: 1.75;
    color: var(--text);
}
.session-title-big {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text);
    margin-top: 0.3rem;
}

/* ── Step bars ── */
.step-bar {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.5rem 0.75rem;
    border-radius: 8px;
    background: var(--s2);
    border: 1px solid var(--border);
    margin-bottom: 0.4rem;
    font-size: 0.8rem;
    transition: all 0.3s;
}
.step-bar.active { border-color: var(--acc); background: rgba(232,197,71,0.06); }
.step-bar.done   { border-color: rgba(79,209,197,0.35); background: rgba(79,209,197,0.04); }
.dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
    background: var(--border2);
}
.dot.active { background: var(--acc); box-shadow: 0 0 6px var(--acc); }
.dot.done   { background: var(--acc2); }
.step-label { flex: 1; color: var(--muted); }
.step-bar.active .step-label { color: var(--text); }
.step-bar.done   .step-label { color: var(--acc2); }
.step-check { color: var(--acc2); font-size: 0.8rem; }

/* ── Progress bar ── */
.pbar-wrap {
    background: var(--s2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    display: flex;
    align-items: center;
    gap: 0.75rem;
    font-size: 0.8rem;
    margin-bottom: 1rem;
}
.pbar-track {
    flex: 1;
    height: 4px;
    background: var(--border2);
    border-radius: 2px;
    overflow: hidden;
}
.pbar-fill {
    height: 100%;
    background: var(--acc);
    border-radius: 2px;
    transition: width 0.4s ease;
}

/* ── Inputs & Buttons ── */
.stTextInput > div > div > input,
.stSelectbox > div > div {
    background: var(--s2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.8rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--acc) !important;
    box-shadow: 0 0 0 2px rgba(232,197,71,0.15) !important;
}
.stButton > button {
    background: var(--acc) !important;
    color: #08090d !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.08em !important;
    padding: 0.6rem 1.5rem !important;
    text-transform: uppercase !important;
    transition: all 0.18s !important;
}
.stButton > button:hover {
    background: #f0d060 !important;
    transform: translateY(-1px) !important;
}
.stButton > button[kind="secondary"] {
    background: var(--s2) !important;
    color: var(--muted) !important;
    border: 1px solid var(--border2) !important;
}

/* ── Section header ── */
.section-hdr {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--dim);
    padding: 0.25rem 0 0.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.75rem;
    margin-top: 0.25rem;
}

/* ── List items ── */
.item-list { list-style: none; padding: 0; margin: 0; }
.item-list li {
    display: flex;
    gap: 0.6rem;
    align-items: flex-start;
    font-size: 0.84rem;
    line-height: 1.55;
    margin-bottom: 0.55rem;
    color: var(--text);
}
.item-list li::before {
    content: '';
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--acc);
    flex-shrink: 0;
    margin-top: 0.42rem;
}
.item-list.cyan   li::before { background: var(--acc2); }
.item-list.orange li::before { background: var(--acc3); }

/* ── Transcript ── */
.transcript-box {
    background: var(--s2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.76rem;
    line-height: 1.8;
    color: var(--muted);
    max-height: 250px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}

/* ── Chat ── */
.chat-container {
    background: var(--s1);
    border: 1px solid var(--border);
    border-radius: var(--r);
    padding: 1.25rem;
    max-height: 400px;
    overflow-y: auto;
    margin-bottom: 0.75rem;
}
.chat-msg { margin-bottom: 0.85rem; display: flex; flex-direction: column; gap: 0.2rem; }
.chat-msg.user  { align-items: flex-end; }
.chat-msg.bot   { align-items: flex-start; }
.chat-lbl {
    font-size: 0.62rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
}
.chat-msg.user .chat-lbl { color: var(--acc); }
.chat-msg.bot  .chat-lbl { color: var(--acc2); }
.bubble {
    display: inline-block;
    padding: 0.6rem 1rem;
    border-radius: 10px;
    font-size: 0.84rem;
    line-height: 1.6;
    max-width: 88%;
}
.chat-msg.user .bubble {
    background: rgba(232,197,71,0.12);
    border: 1px solid rgba(232,197,71,0.2);
}
.chat-msg.bot .bubble {
    background: rgba(79,209,197,0.08);
    border: 1px solid rgba(79,209,197,0.15);
}

/* ── Empty state ── */
.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 5rem 2rem;
    text-align: center;
}
.empty-icon  { font-size: 4rem; opacity: 0.3; margin-bottom: 1rem; }
.empty-title { font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 700; color: var(--muted); margin-bottom: 0.5rem; }
.empty-sub   { color: var(--dim); font-size: 0.84rem; max-width: 360px; line-height: 1.7; }
.tag-row     { display: flex; gap: 0.5rem; flex-wrap: wrap; justify-content: center; margin-top: 1.25rem; }
.tag {
    padding: 0.25rem 0.65rem;
    border-radius: 4px;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border: 1px solid var(--border2);
    color: var(--muted);
}

/* ── Misc ── */
hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 1rem 0 !important; }
label { color: var(--muted) !important; font-size: 0.78rem !important; }
.stProgress > div > div > div { background: var(--acc) !important; }
.stSpinner > div { border-top-color: var(--acc) !important; }
[data-testid="stMarkdownContainer"] p { color: var(--text) !important; }
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--acc); }
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────────────────────────
for key, default in {
    "result": None,
    "chat_history": [],
    "pipeline_done": False,
    "pipeline_steps": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Helpers ────────────────────────────────────────────────────────────────────
STEP_META = [
    ("audio",      "🔊", "Audio Processing"),
    ("transcript", "📝", "Transcription"),
    ("title",      "🏷️",  "Title Generation"),
    ("summary",    "📋", "Summarisation"),
    ("extract",    "🔍", "Extraction"),
    ("rag",        "🧠", "RAG Engine"),
]
STEP_PCT = {"audio": 16, "transcript": 33, "title": 50, "summary": 66, "extract": 83, "rag": 100}


def render_step(key: str, icon: str, label: str):
    state = st.session_state.pipeline_steps.get(key, "pending")
    bar_cls = "step-bar active" if state == "active" else ("step-bar done" if state == "done" else "step-bar")
    dot_cls = "dot active" if state == "active" else ("dot done" if state == "done" else "dot")
    check   = "✓" if state == "done" else ""
    st.markdown(f"""
    <div class="{bar_cls}">
        <div class="{dot_cls}"></div>
        <span class="step-label">{icon} {label}</span>
        <span class="step-check">{check}</span>
    </div>""", unsafe_allow_html=True)


def set_step(key: str, state: str, pbar_ph=None, pbar_label_ph=None):
    st.session_state.pipeline_steps[key] = state
    if pbar_ph and state == "active":
        pct = STEP_PCT[key]
        meta = next(m for m in STEP_META if m[0] == key)
        pbar_label_ph.markdown(f'<div style="font-size:.78rem;color:var(--muted);margin-bottom:.4rem">{meta[2]}…</div>', unsafe_allow_html=True)
        pbar_ph.markdown(f"""
        <div class="pbar-wrap">
            <div class="pbar-track"><div class="pbar-fill" style="width:{pct}%"></div></div>
            <span style="font-size:.75rem;color:var(--acc);min-width:36px;text-align:right">{pct}%</span>
        </div>""", unsafe_allow_html=True)


def card(accent_cls: str, icon: str, title: str, body_html: str):
    return f"""
    <div class="card">
        <div class="card-accent {accent_cls}"></div>
        <div class="card-title-txt">{icon} {title}</div>
        <div class="card-body">{body_html}</div>
    </div>"""


def reveal_card(placeholder, html: str, delay: float = 0.15):
    time.sleep(delay)
    placeholder.markdown(html, unsafe_allow_html=True)


# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:.25rem">
        <div style="width:36px;height:36px;background:var(--acc);border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:18px">🎬</div>
        <div>
            <div style="font-family:'Fira Code',monospace;font-size:.95rem;font-weight:500">vid.ai</div>
            <div style="font-size:.62rem;color:var(--muted);letter-spacing:.12em;text-transform:uppercase">Meeting Intelligence</div>
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div style="font-size:.65rem;color:var(--muted);letter-spacing:.15em;text-transform:uppercase;margin-bottom:.4rem">Input Source</div>', unsafe_allow_html=True)
    source = st.text_input("", placeholder="https://youtube.com/watch?v=... or /path/file.mp4", label_visibility="collapsed")

    st.markdown('<div style="font-size:.65rem;color:var(--muted);letter-spacing:.15em;text-transform:uppercase;margin-bottom:.4rem;margin-top:.5rem">Language</div>', unsafe_allow_html=True)
    language = st.selectbox("", ["english", "hinglish"], label_visibility="collapsed")

    run_btn = st.button("⚡  Analyse", use_container_width=True)

    if st.session_state.pipeline_steps:
        st.markdown("---")
        st.markdown('<div style="font-size:.65rem;color:var(--muted);letter-spacing:.15em;text-transform:uppercase;margin-bottom:.5rem">Pipeline</div>', unsafe_allow_html=True)
        for key, icon, label in STEP_META:
            render_step(key, icon, label)

# ─── Main Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-title">AI Video <span>Assistant</span></div>
<div class="hero-sub">transcribe · summarise · chat with your meetings</div>
""", unsafe_allow_html=True)
st.markdown("---")

# ─── Run Pipeline ────────────────────────────────────────────────────────────────
if run_btn:
    if not source.strip():
        st.error("Enter a YouTube URL or file path first.")
    else:
        st.session_state.pipeline_done = False
        st.session_state.result        = None
        st.session_state.chat_history  = []
        st.session_state.pipeline_steps = {}

        pbar_label_ph = st.empty()
        pbar_ph       = st.empty()

        try:
            # ── Audio ──
            set_step("audio", "active", pbar_ph, pbar_label_ph)
            st.rerun() if False else None          # triggers sidebar repaint on next natural rerun
            chunks = process_input(source)
            set_step("audio", "done")

            # ── Transcript ──
            set_step("transcript", "active", pbar_ph, pbar_label_ph)
            transcript = transcribe_all(chunks, language)
            set_step("transcript", "done")

            # ── Title ──
            set_step("title", "active", pbar_ph, pbar_label_ph)
            title = generate_title(transcript)
            set_step("title", "done")

            # ── Summary ──
            set_step("summary", "active", pbar_ph, pbar_label_ph)
            summary = summarize(transcript)
            set_step("summary", "done")

            # ── Extraction ──
            set_step("extract", "active", pbar_ph, pbar_label_ph)
            action_items = extract_action_items(transcript)
            decisions    = extract_key_decisions(transcript)
            questions    = extract_questions(transcript)
            set_step("extract", "done")

            # ── RAG ──
            set_step("rag", "active", pbar_ph, pbar_label_ph)
            rag_chain = build_rag_chain(transcript)
            set_step("rag", "done")

            st.session_state.result = {
                "title":          title,
                "transcript":     transcript,
                "summary":        summary,
                "action_items":   action_items,
                "key_decisions":  decisions,
                "open_questions": questions,
                # Do NOT store rag_chain — it's a live object that breaks across reruns.
                # We rebuild it on-the-fly from the persisted vector store.
            }
            st.session_state.pipeline_done = True

            pbar_label_ph.empty()
            pbar_ph.markdown("""
            <div class="pbar-wrap">
                <div class="pbar-track"><div class="pbar-fill" style="width:100%"></div></div>
                <span style="font-size:.75rem;color:var(--acc2);min-width:80px;text-align:right">✓ Complete</span>
            </div>""", unsafe_allow_html=True)
            time.sleep(0.4)
            pbar_ph.empty()
            st.rerun()

        except Exception as e:
            for k, _, _ in STEP_META:
                if st.session_state.pipeline_steps.get(k) == "active":
                    st.session_state.pipeline_steps[k] = "pending"
            pbar_label_ph.empty()
            pbar_ph.empty()
            st.error(f"❌ Pipeline failed: {e}")

# ─── Results — Sequential Reveal ─────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    # ── Session Title ────────────────────────────────────────────────────────────
    title_ph = st.empty()
    reveal_card(title_ph, f"""
    <div class="card" style="background:var(--s2);border-color:var(--border2)">
        <div class="card-accent"></div>
        <div class="card-title-txt">📌 Session Title</div>
        <div class="session-title-big">{r['title']}</div>
    </div>""", delay=0.0)

    st.markdown('<div class="section-hdr">Overview</div>', unsafe_allow_html=True)

    # ── Summary + Transcript ─────────────────────────────────────────────────────
    col1, col2 = st.columns([3, 2], gap="medium")

    with col1:
        summary_ph = st.empty()
        reveal_card(summary_ph, card("", "📋", "Summary", f"<p>{r['summary']}</p>"), delay=0.15)

    with col2:
        transcript_ph = st.empty()
        reveal_card(transcript_ph, f"""
        <div class="card">
            <div class="card-accent cyan"></div>
            <div class="card-title-txt">📝 Full Transcript</div>
            <div class="transcript-box">{r['transcript']}</div>
        </div>""", delay=0.30)

    st.markdown('<div class="section-hdr" style="margin-top:.75rem">Extraction Results</div>', unsafe_allow_html=True)

    # ── Action Items | Decisions | Questions ─────────────────────────────────────
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        ai_ph = st.empty()
        reveal_card(ai_ph, card("", "✅", "Action Items", f"<p>{r['action_items']}</p>"), delay=0.45)

    with c2:
        dec_ph = st.empty()
        reveal_card(dec_ph, card("cyan", "🔑", "Key Decisions", f"<p>{r['key_decisions']}</p>"), delay=0.60)

    with c3:
        q_ph = st.empty()
        reveal_card(q_ph, card("orange", "❓", "Open Questions", f"<p>{r['open_questions']}</p>"), delay=0.75)

    st.markdown('<div class="section-hdr" style="margin-top:.75rem">Chat with Meeting</div>', unsafe_allow_html=True)

    # ── Chat ─────────────────────────────────────────────────────────────────────
    chat_ph = st.empty()
    time.sleep(0.9)

    with chat_ph.container():
        # Build chat history HTML
        if st.session_state.chat_history:
            chat_html = '<div class="chat-container">'
            for msg in st.session_state.chat_history:
                role_cls = "user" if msg["role"] == "user" else "bot"
                lbl      = "You" if msg["role"] == "user" else "🤖 Assistant"
                chat_html += f"""
                <div class="chat-msg {role_cls}">
                    <span class="chat-lbl">{lbl}</span>
                    <div class="bubble">{msg['content']}</div>
                </div>"""
            chat_html += "</div>"
            st.markdown(chat_html, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="chat-container" style="text-align:center;padding:2.5rem;color:var(--dim)">
                <div style="font-size:2rem;margin-bottom:.5rem">💬</div>
                <div style="font-size:.84rem">Ask anything about your meeting</div>
            </div>""", unsafe_allow_html=True)

        # Input row
        inp_col, send_col = st.columns([5, 1], gap="small")
        with inp_col:
            user_input = st.text_input(
                "question",
                placeholder="What were the main decisions made?",
                label_visibility="collapsed",
                key="chat_input_field",
            )
        with send_col:
            send_btn = st.button("Send →", use_container_width=True)

        if send_btn and user_input.strip():
            with st.spinner("Thinking…"):
                # Rebuild the rag chain from the persisted vector store each time.
                # This avoids the issue where the Chroma retriever object stored in
                # session state loses its connection after st.rerun().
                rag_chain = load_rag_chain()
                answer = ask_question(rag_chain, user_input.strip())
            st.session_state.chat_history.append({"role": "user",      "content": user_input.strip()})
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat", type="secondary"):
                st.session_state.chat_history = []
                st.rerun()

# ─── Empty State ─────────────────────────────────────────────────────────────────
elif not run_btn:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">🎬</div>
        <div class="empty-title">Ready to Analyse</div>
        <div class="empty-sub">
            Paste a YouTube URL or local file path in the sidebar,
            choose your language, and hit <strong>Analyse</strong>.
        </div>
        <div class="tag-row">
            <span class="tag">Transcription</span>
            <span class="tag">Summarisation</span>
            <span class="tag">RAG Chat</span>
            <span class="tag">Action Items</span>
            <span class="tag">Decisions</span>
        </div>
    </div>""", unsafe_allow_html=True)