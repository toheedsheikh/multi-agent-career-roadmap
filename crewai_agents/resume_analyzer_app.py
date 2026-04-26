# resume_analyzer_app.py
import streamlit as st
from crewai.llm import LLM
from resume_gap_analysis import extract_resume_skills, analyze_gap
from config import GOOGLE_API_KEY

# resume_analyzer_app.py
import streamlit as st
from crewai.llm import LLM
from resume_gap_analysis import extract_resume_skills, analyze_gap
from config import GOOGLE_API_KEY
import os

# -------------------- Main Render Function --------------------
def render_page():
    # st.set_page_config(page_title="Resume Gap Analyzer", layout="wide")
    st.header("📊 GAP Analysis (Resume vs. Job)")
    st.markdown("Detailed comparison to see exactly what you are missing for a specific role.")

    # Initialize LLM
    llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

    # Upload Resume
    uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"], key="gap_resume")

    # Job Role Input
    job_role = st.text_input("💼 Enter Job Role (e.g., Machine Learning Engineer, Data Scientist)", key="gap_job")

    # Submit Button
    if st.button("Analyze Resume", key="gap_btn"):
        if uploaded_file and job_role:
            with st.spinner("Extracting skills... ⏳"):
                # Save uploaded file temporarily
                temp_path = "uploaded_resume_gap.pdf"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.read())

                # Extract skills
                try:
                    resume_skills = extract_resume_skills(temp_path, llm)
                except ValueError as ve:
                    st.error(str(ve))
                    st.stop()
                    
                st.subheader("✅ Extracted Resume Skills")
                st.markdown(resume_skills)

            with st.spinner("Analyzing skill gap... 🔍"):
                # Analyze gap
                gap_result = analyze_gap(resume_skills, job_role, llm)
                st.subheader("📌 Detailed Gap Analysis")
                st.markdown(gap_result)
            
            # Cleanup
            if os.path.exists(temp_path):
                os.remove(temp_path)
        else:
            st.warning("⚠️ Please upload a resume and enter a job role.")

if __name__ == "__main__":
    st.set_page_config(page_title="Resume Gap Analyzer", layout="wide")
    render_page()
