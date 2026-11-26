import streamlit as st

st.set_page_config(page_title="Career Roadmap Strategist", layout="wide")

from views import discover, gap, overview, plan, shared  # noqa: E402

PAGES = {
    "Overview": overview.render,
    "Discover careers": discover.render,
    "Plan toward a goal": plan.render,
    "Gap analysis": gap.render,
}

shared.inject_css()
st.sidebar.markdown("### Career Roadmap Strategist")
choice = st.sidebar.radio("Go to", list(PAGES), label_visibility="collapsed")
st.sidebar.caption("Final year major project")
PAGES[choice]()
