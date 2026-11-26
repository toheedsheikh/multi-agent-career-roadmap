import html

import streamlit as st

from roadmap import advisors, config
from roadmap.demo import SAMPLE_INTERESTS
from roadmap.personas import PERSONAS
from roadmap.skills import summarize_resume

from .shared import resume_input, roadmap_tabs, status_badge, steps_markdown

KEY = "discover_result"


def _persona(name):
    return next(p for p in PERSONAS if p["name"] == name)


def render():
    st.header("Discover careers")
    st.caption("Divergent thinking: each advisor decides on their own which goal and path suit you.")
    status_badge()

    resume_text = resume_input("disc")
    if config.DEMO and "disc_interests" not in st.session_state:
        st.session_state["disc_interests"] = SAMPLE_INTERESTS
    interests = st.text_area("What are you interested in?", key="disc_interests", height=90,
                             placeholder="Subjects, kinds of work, things you enjoy")

    if st.button("Ask the four advisors", type="primary"):
        if not resume_text or not interests.strip():
            st.warning("Add a resume and a few words about your interests first.")
        else:
            _ask_advisors(resume_text, interests)

    if KEY in st.session_state:
        _show(st.session_state[KEY])


def _progress(bar):
    def tick(done, total, name):
        bar.progress(done / total, text=f"{name} is done ({done}/{total})")
    return tick


def _ask_advisors(resume_text, interests):
    bar = st.progress(0.0, text="Reading the resume")
    try:
        summary = summarize_resume(resume_text)
        results = advisors.run_all_advisors(summary, interests, on_progress=_progress(bar))
    except Exception as e:
        bar.empty()
        st.error(f"Something went wrong: {e}")
        return
    bar.empty()
    st.session_state[KEY] = {"summary": summary, "results": results}


def _show(data):
    results = data["results"]
    st.divider()
    st.subheader("Four proposals")
    with st.expander("What the advisors saw in the resume"):
        st.markdown(data["summary"])

    cols = st.columns(2)
    for i, r in enumerate(results):
        with cols[i % 2]:
            st.markdown(
                f'<div class="card"><div class="who">{html.escape(r["persona"])}</div>'
                f'<div class="goal">{html.escape(r["goal"])}</div>'
                f'<div class="why">{html.escape(r["reason"])}</div></div>',
                unsafe_allow_html=True)
            st.write("")

    st.subheader("Paths")
    roadmap_tabs(results, lambda name: f"Priority: {_persona(name)['goal']}")

    report = "\n".join(steps_markdown(f"{r['persona']}: {r['goal']}", r["steps"]) for r in results)
    st.download_button("Download as Markdown", report, file_name="career-paths.md", mime="text/markdown")
