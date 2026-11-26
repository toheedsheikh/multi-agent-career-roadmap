import streamlit as st

from roadmap import advisors, config
from roadmap.demo import SAMPLE_INTERESTS
from roadmap.personas import PERSONAS
from roadmap.skills import summarize_resume

from .shared import graph_view, resume_input, status_badge, steps_markdown, steps_timeline
import html

KEY = "discover_result"


def render():
    st.header("Discover careers")
    st.caption("Divergent thinking: four advisors, four different answers.")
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
            _run(resume_text, interests)

    if KEY in st.session_state:
        _show(st.session_state[KEY])


def _run(resume_text, interests):
    bar = st.progress(0.0, text="Reading the resume")
    try:
        summary = summarize_resume(resume_text)

        def tick(done, total, name):
            bar.progress(done / total, text=f"{name} is done ({done}/{total})")

        results = advisors.run_all_advisors(summary, interests, on_progress=tick)
    except Exception as e:
        bar.empty()
        st.error(f"Something went wrong: {e}")
        return
    bar.empty()
    st.session_state[KEY] = {"summary": summary, "results": results}


def _show(data):
    results = data["results"]
    st.divider()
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
    tabs = st.tabs([r["persona"] for r in results])
    for tab, r in zip(tabs, results):
        with tab:
            persona = next(p for p in PERSONAS if p["name"] == r["persona"])
            st.caption(f"Priority: {persona['goal']}")
            left, right = st.columns([5, 6])
            with left:
                steps_timeline(r["steps"])
            with right:
                graph_view(r["steps"], 480)
            with st.expander("Raw answer"):
                st.text(r["raw"])

    report = "\n".join(steps_markdown(f"{r['persona']}: {r['goal']}", r["steps"]) for r in results)
    st.download_button("Download as Markdown", report, file_name="career-paths.md", mime="text/markdown")
