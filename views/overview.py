import streamlit as st

from .shared import status_badge


def render():
    st.title("Career Roadmap Strategist")
    status_badge()
    st.write("")
    st.markdown(
        "A small multi-agent system that looks at a resume from several points of view. "
        "Four advisors with different priorities (reuse what you have, follow your interests, "
        "stay relevant long term, get hired fast) each give their own answer."
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Discover careers")
        st.markdown("**Divergent.** You give a resume and your interests. Each advisor decides on their own "
                    "which career suits you and draws the path to it, so you get four goals and four paths.")
    with right:
        st.subheader("Plan toward a goal")
        st.markdown("**Convergent.** The same inputs plus a target goal. All four advisors plan for that one goal. "
                    "Their paths differ, but they all point at the same place.")
    st.subheader("Gap analysis")
    st.markdown("Compare a resume with a target role: what matches, what is missing, "
                "and what to learn first.")
    st.caption("Pick one from the sidebar.")
