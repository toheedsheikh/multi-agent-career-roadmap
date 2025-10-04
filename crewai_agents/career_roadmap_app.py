# career_roadmap_app.py
import streamlit as st
from crewai.llm import LLM
from career_roadmap_generator import extract_resume_skills, generate_linear_roadmap, GOOGLE_API_KEY

# Initialize LLM
llm = LLM(
    model="vertex_ai/gemini-1.5-flash-001",  # ✅ use vertex_ai prefix
    api_key=GOOGLE_API_KEY,                  # your GCP API key
    api_base="https://us-central1-aiplatform.googleapis.com/v1"  # ✅ force v1 API
)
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
            resume_skills = extract_resume_skills(temp_path, llm)
            st.subheader("✅ Extracted Skills")
            st.markdown(resume_skills)

        with st.spinner("Generating linear career roadmap... 🛤️"):
            # Generate roadmap
            roadmap_result = generate_linear_roadmap(resume_skills, job_role, llm)
            st.subheader("📌 Linear Career Roadmap")
            st.markdown(roadmap_result)

    else:
        st.warning("⚠️ Please upload a resume and enter a target job role.")
