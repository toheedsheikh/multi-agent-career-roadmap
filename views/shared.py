import html

import streamlit as st
import streamlit.components.v1 as components

from roadmap import config
from roadmap.demo import SAMPLE_RESUME
from roadmap.graph import roadmap_html
from roadmap.resume import read_pdf

CSS = """
<style>
.block-container {padding-top: 2.2rem; max-width: 1150px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.badge {display:inline-block; padding:2px 10px; border-radius:999px; font-size:0.78rem; font-weight:600;}
.badge-demo {background:#fff7ed; color:#c2410c; border:1px solid #fed7aa;}
.badge-live {background:#ecfdf5; color:#047857; border:1px solid #a7f3d0;}
.card {border:1px solid #e2e8f0; border-radius:10px; padding:16px 18px; background:#fff; height:100%;}
.card .who {font-size:0.78rem; text-transform:uppercase; letter-spacing:0.06em; color:#64748b; font-weight:600;}
.card .goal {font-size:1.15rem; font-weight:700; margin:4px 0 6px 0; color:#1e293b;}
.card .why {font-size:0.92rem; color:#475569;}
.step {display:flex; gap:12px; margin-bottom:12px;}
.step .num {flex:0 0 28px; height:28px; border-radius:50%; background:#2563eb; color:#fff;
            font-weight:700; font-size:0.85rem; display:flex; align-items:center; justify-content:center;}
.step .body .t {font-weight:600; color:#1e293b;}
.step .body .d {font-size:0.9rem; color:#64748b;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def status_badge():
    if config.DEMO:
        st.markdown('<span class="badge badge-demo">Demo mode</span>', unsafe_allow_html=True)
        st.caption("No API key found, so the app shows prewritten sample output. "
                   "Put GOOGLE_API_KEY in .env for live results.")
    else:
        st.markdown(f'<span class="badge badge-live">Live: {html.escape(config.MODEL)}</span>',
                    unsafe_allow_html=True)


def resume_input(prefix):
    """PDF upload or pasted text. Returns the text, or None if nothing yet."""
    mode = st.radio("Resume", ["Upload PDF", "Paste text"], horizontal=True,
                    key=f"{prefix}_mode", label_visibility="collapsed")
    if mode == "Upload PDF":
        uploaded = st.file_uploader("Resume (PDF)", type=["pdf"], key=f"{prefix}_pdf")
        if not uploaded:
            return None
        try:
            return read_pdf(uploaded)
        except Exception as e:
            st.error(f"Could not read that PDF: {e}")
            return None

    text_key = f"{prefix}_text"
    if st.button("Fill with a sample resume", key=f"{prefix}_sample"):
        st.session_state[text_key] = SAMPLE_RESUME
    return st.text_area("Resume text", key=text_key, height=210,
                        placeholder="Paste your resume here") or None


def steps_timeline(steps):
    if not steps:
        st.info("No steps could be read from the answer. The raw text is below.")
        return
    rows = []
    for i, s in enumerate(steps, 1):
        detail = f'<div class="d">{html.escape(s["detail"])}</div>' if s["detail"] else ""
        rows.append(f'<div class="step"><div class="num">{i}</div>'
                    f'<div class="body"><div class="t">{html.escape(s["title"])}</div>{detail}</div></div>')
    st.markdown("".join(rows), unsafe_allow_html=True)


def graph_view(steps, height=520):
    if steps:
        components.html(roadmap_html(steps, height), height=height + 10, scrolling=False)


def steps_markdown(title, steps):
    lines = [f"## {title}", ""]
    for i, s in enumerate(steps, 1):
        lines.append(f"{i}. **{s['title']}**" + (f" - {s['detail']}" if s["detail"] else ""))
    return "\n".join(lines) + "\n"


def roadmap_tabs(results, focus_for):
    """One tab per advisor: step list on the left, flow chart on the right."""
    tabs = st.tabs([r["persona"] for r in results])
    for tab, r in zip(tabs, results):
        with tab:
            st.caption(focus_for(r["persona"]))
            left, right = st.columns([5, 6])
            with left:
                steps_timeline(r["steps"])
            with right:
                graph_view(r["steps"], 480)
            with st.expander("Raw answer"):
                st.text(r["raw"])
