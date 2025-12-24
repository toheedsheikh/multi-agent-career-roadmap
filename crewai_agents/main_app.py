import streamlit as st
import os

# Set page config once at the very start
st.set_page_config(page_title="Multi-Agent Career System", layout="wide", page_icon="🚀")

def main():
    st.sidebar.title("🚀 Smart Career System")
    st.sidebar.markdown("---")
    
    # Navigation
    page = st.sidebar.radio("Navigate", [
        "🏠 Home",
        "🧭 Career Discovery (Divergent)", 
        "🎯 Roadmap Generator (Convergent)",
        "🔍 Gap Analysis"
    ])

    st.sidebar.markdown("---")
    st.sidebar.info("Major Project: Multi-Agent Roadmap Generation System")

    # Routing
    if page == "🏠 Home":
        render_home()
    elif page == "🧭 Career Discovery (Divergent)":
        import multi_agent_career_advisor as divergent
        divergent.render_page()
    elif page == "🎯 Roadmap Generator (Convergent)":
        import multi_persona_roadmap_app as convergent
        convergent.render_page()
    elif page == "🔍 Gap Analysis":
        import resume_analyzer_app as gap_analysis
        gap_analysis.render_page()

def render_home():
    st.title("🎓 Multi-Agent Career Roadmap System")
    st.markdown("""
    Welcome to the **AI-Powered Career Strategist**. This system uses a team of intelligent agents to help you plan your future.
    
    ### 🧠 How It Works
    
    #### 1. 🧭 Divergent Reasoning (Career Discovery)
    *   **"I don't know what I want to be."**
    *   Our agents (The Profit Maximizer, The Passionate, The Strategist) will analyze your resume and interests to suggest the best path for you.
    
    #### 2. 🎯 Convergent Reasoning (Roadmap Generation)
    *   **"I know my goal, but I need a plan."**
    *   Choose a learning persona (e.g., *Academic*, *Hacker*, *Fast-Track*) and get a detailed, step-by-step roadmap to your dream job.
    
    #### 3. 🔍 Gap Analysis
    *   **"Am I ready?"**
    *   Upload your resume and a target job description to see what skills you are missing.
    """)
    
    st.success("👈 Select a tool from the sidebar to get started!")

if __name__ == "__main__":
    main()
