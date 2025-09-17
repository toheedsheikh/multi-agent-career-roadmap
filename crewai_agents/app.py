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

        # Handle if result is string or dict
        if isinstance(result, str):
            skills = [s.strip() for s in result.replace("\n", ",").split(",") if s.strip()]
        elif isinstance(result, dict):
            skills = result.get("skills", [])
        elif isinstance(result, list):
            skills = result
        else:
            skills = []

        if skills:
            st.success("✅ Skills Extracted Successfully")
            
            # Show skills as tags
            st.subheader("Extracted Skills:")
            for skill in skills:
                st.markdown(f"- 🟢 **{skill}**")
        else:
            st.warning("No skills found. Try with a different resume.")
