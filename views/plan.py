import streamlit as st

from roadmap import advisors
from roadmap.personas import PERSONAS
from roadmap.skills import extract_skills

from .shared import graph_view, resume_input, status_badge, steps_markdown, steps_timeline

KEY = "plan_result"


def render():
    st.header("Plan a roadmap")
    st.caption("Convergent thinking: one target role, four ways to get there.")
    status_badge()

    resume_text = resume_input("plan")
    role = st.text_input("Target role", key="plan_role", placeholder="e.g. Machine Learning Engineer")

    if st.button("Build the roadmaps", type="primary"):
        if not resume_text or not role.strip():
            st.warning("Add a resume and a target role first.")
        else:
            _run(resume_text, role.strip())

    if KEY in st.session_state:
        _show(st.session_state[KEY])


def _run(resume_text, role):
    bar = st.progress(0.0, text="Extracting skills")
    try:
        skills = extract_skills(resume_text)

        def tick(done, total, name):
            bar.progress(done / total, text=f"{name} is done ({done}/{total})")

        results = advisors.build_all_roadmaps(skills, role, on_progress=tick)
    except Exception as e:
        bar.empty()
        st.error(f"Something went wrong: {e}")
        return
    bar.empty()
    st.session_state[KEY] = {"role": role, "skills": skills, "results": results}


def _show(data):
    st.divider()
    st.subheader(f"Roadmaps to: {data['role']}")
    with st.expander("Skills found in the resume"):
        st.markdown(data["skills"])

    tabs = st.tabs([r["persona"] for r in data["results"]])
    for tab, r in zip(tabs, data["results"]):
        with tab:
            persona = next(p for p in PERSONAS if p["name"] == r["persona"])
            st.caption(f"Focus: {persona['focus']}")
            left, right = st.columns([5, 6])
            with left:
                steps_timeline(r["steps"])
            with right:
                graph_view(r["steps"], 480)
            with st.expander("Raw answer"):
                st.text(r["raw"])

    report = "\n".join(steps_markdown(f"{r['persona']} roadmap to {data['role']}", r["steps"])
                       for r in data["results"])
    st.download_button("Download as Markdown", report, file_name="roadmaps.md", mime="text/markdown")
