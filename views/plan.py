import streamlit as st

from roadmap import advisors, config
from roadmap.demo import SAMPLE_INTERESTS, SAMPLE_ROLE
from roadmap.personas import PERSONAS
from roadmap.skills import extract_skills

from .shared import resume_input, roadmap_tabs, status_badge, steps_markdown

KEY = "plan_result"


def _persona(name):
    return next(p for p in PERSONAS if p["name"] == name)


def render():
    st.header("Plan toward a goal")
    st.caption("Convergent thinking: the same inputs as before plus one target goal. "
               "The four advisors take different paths, but all of them end at that goal.")
    status_badge()

    resume_text = resume_input("plan")
    if config.DEMO:
        st.session_state.setdefault("plan_interests", SAMPLE_INTERESTS)
        st.session_state.setdefault("plan_role", SAMPLE_ROLE)
        st.caption(f"Demo mode: the sample roadmaps are written for {SAMPLE_ROLE}, whatever you type below.")
    interests = st.text_area("What are you interested in?", key="plan_interests", height=90,
                             placeholder="Subjects, kinds of work, things you enjoy")
    role = st.text_input("Target goal", key="plan_role", placeholder="e.g. Machine Learning Engineer")

    if st.button("Build the roadmaps", type="primary"):
        if not resume_text or not role.strip():
            st.warning("Add a resume and a target goal first.")
        else:
            _run(resume_text, interests.strip(), role.strip())

    if KEY in st.session_state:
        _show(st.session_state[KEY])


def _run(resume_text, interests, role):
    bar = st.progress(0.0, text="Extracting skills")
    try:
        skills = extract_skills(resume_text)

        def tick(done, total, name):
            bar.progress(done / total, text=f"{name} is done ({done}/{total})")

        results = advisors.build_all_roadmaps(skills, role, interests, on_progress=tick)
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

    roadmap_tabs(data["results"], lambda name: f"Focus: {_persona(name)['focus']}")

    report = "\n".join(steps_markdown(f"{r['persona']} roadmap to {data['role']}", r["steps"])
                       for r in data["results"])
    st.download_button("Download as Markdown", report, file_name="roadmaps.md", mime="text/markdown")
