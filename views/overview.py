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
        st.markdown("You do not know the goal yet. Upload a resume and describe your interests. "
                    "Each advisor picks a career for you, explains why, and draws the path to it.")
    with right:
        st.subheader("Plan a roadmap")
        st.markdown("You know the role. Each advisor writes a roadmap to it in their own style, "
                    "shown as a step list and a flow chart.")
    st.subheader("Gap analysis")
    st.markdown("Compare a resume with a target role: what matches, what is missing, "
                "and what to learn first.")
    st.caption("Pick one from the sidebar.")
