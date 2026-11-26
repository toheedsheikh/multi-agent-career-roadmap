import streamlit as st

from roadmap import advisors
from roadmap.skills import extract_skills

from .shared import resume_input, status_badge

KEY = "gap_result"


def render():
    st.header("Gap analysis")
    st.caption("What a resume has and what a role still needs.")
    status_badge()

    resume_text = resume_input("gap")
    role = st.text_input("Target role", key="gap_role", placeholder="e.g. Data Scientist")

    if st.button("Analyze", type="primary"):
        if not resume_text or not role.strip():
            st.warning("Add a resume and a target role first.")
        else:
            with st.spinner("Comparing skills"):
                try:
                    skills = extract_skills(resume_text)
                    analysis = advisors.analyze_gap(skills, role.strip())
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                else:
                    st.session_state[KEY] = {"role": role.strip(), "skills": skills, "analysis": analysis}

    if KEY in st.session_state:
        data = st.session_state[KEY]
        st.divider()
        st.subheader(f"Resume vs {data['role']}")
        with st.expander("Skills found in the resume"):
            st.markdown(data["skills"])
        st.markdown(data["analysis"])
        st.download_button("Download as Markdown", data["analysis"], file_name="gap-analysis.md",
                           mime="text/markdown")
