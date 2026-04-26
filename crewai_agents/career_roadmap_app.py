# career_roadmap_app.py
import streamlit as st
from crewai.llm import LLM
from career_roadmap_generator import extract_resume_skills, generate_linear_roadmap
from config import GOOGLE_API_KEY

# Initialize LLM
llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

st.set_page_config(page_title="Career Roadmap Generator", layout="wide")
st.title("🛤️ Career Roadmap Generator")

# Upload Resume
uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])

# Job Role Input
job_role = st.text_input("💼 Enter Target Job Role (e.g., Machine Learning Engineer, Data Scientist, Product Manager)")

# Generate Roadmap Button
if st.button("Generate Career Roadmap"):
    if uploaded_file and job_role:
        with st.spinner("Extracting skills from resume... ⏳"):
            # Save uploaded file temporarily
            temp_path = "uploaded_resume.pdf"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.read())

            # Extract skills
            try:
                resume_skills = extract_resume_skills(temp_path, llm)
            except ValueError as ve:
                st.error(str(ve))
                st.stop()
                
            st.subheader("✅ Extracted Skills")
            st.markdown(resume_skills)

        with st.spinner("Generating linear career roadmap... 🛤️"):
            # Generate roadmap
            roadmap_result = generate_linear_roadmap(resume_skills, job_role, llm)
            st.subheader("📌 Linear Career Roadmap")
            st.markdown(roadmap_result)

    else:
        st.warning("⚠️ Please upload a resume and enter a target job role.")
