# app.py
import streamlit as st
from resume_skill_extractor import extract_skills_from_resume

st.set_page_config(page_title="Resume Skill Extractor", layout="wide")

st.title("📄 Resume Skill Extractor (CrewAI + Gemini)")

uploaded_file = st.file_uploader("Upload a Resume PDF", type=["pdf"])

if uploaded_file is not None:
    # Save uploaded file temporarily
    with open("temp_resume.pdf", "wb") as f:
        f.write(uploaded_file.read())

    # Add a button
    if st.button("Extract Skills"):
        st.info("Extracting skills... please wait ⏳")
        result = extract_skills_from_resume("temp_resume.pdf")

        st.success("✅ Skills Extracted")
        st.json(result)  # Pretty JSON display
