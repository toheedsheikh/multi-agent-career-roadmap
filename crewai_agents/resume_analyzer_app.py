# resume_analyzer_app.py
import streamlit as st
from crewai.llm import LLM
from resume_gap_analysis import extract_resume_skills, analyze_gap, GOOGLE_API_KEY

# Initialize LLM
llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

st.set_page_config(page_title="Resume Gap Analyzer", layout="wide")
st.title("📊 Resume Gap Analyzer")

# Upload Resume
uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])

# Job Role Input
job_role = st.text_input("💼 Enter Job Role (e.g., Machine Learning Engineer, Data Scientist, Web Developer)")

# Submit Button
if st.button("Analyze Resume"):
    if uploaded_file and job_role:
        with st.spinner("Extracting skills... ⏳"):
            # Save uploaded file temporarily
            temp_path = "uploaded_resume.pdf"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())

            # Extract skills
            resume_skills = extract_resume_skills(temp_path, llm)
            st.subheader("✅ Extracted Resume Skills")
            st.markdown(resume_skills)

        with st.spinner("Analyzing skill gap... 🔍"):
            # Analyze gap
            gap_result = analyze_gap(resume_skills, job_role, llm)
            st.subheader("📌 Detailed Gap Analysis")
            st.markdown(gap_result)
    else:
        st.warning("⚠️ Please upload a resume and enter a job role.")
