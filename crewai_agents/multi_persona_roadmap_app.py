# multi_persona_roadmap_app.py
import streamlit as st
from career_roadmap_generator import extract_resume_skills, GOOGLE_API_KEY
from multi_persona_roadmap_generator import generate_persona_roadmaps, PERSONAS
from crewai.llm import LLM
import tempfile
import os

st.set_page_config(page_title="AI Career Roadmap Generator", layout="wide")
st.title("🌍 Multi-Persona Career Roadmap Generator")

# LLM setup
llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

# Upload Resume
uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])
job_role = st.text_input("💼 Enter Target Job Role (e.g., Data Scientist, ML Engineer)")

if st.button("🚀 Generate Persona-Based Roadmaps"):
    if uploaded_file and job_role:
        with st.spinner("Extracting skills..."):
            temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            temp_pdf.write(uploaded_file.read())
            temp_pdf.close()

            resume_skills = extract_resume_skills(temp_pdf.name, llm)
            st.subheader("✅ Extracted Skills")
            st.markdown(resume_skills)

        with st.spinner("Generating persona-based roadmaps..."):
            all_roadmaps = generate_persona_roadmaps(resume_skills, job_role, llm)

        st.divider()
        st.subheader("🧠 Persona-Based Linear Roadmaps")

        for persona in PERSONAS:
            name = persona["name"]
            roadmap_text = all_roadmaps.get(name, "No roadmap generated.")
            with st.expander(f"🎯 {name} Roadmap"):
                st.markdown(f"**Goal:** {persona['goal']}")
                st.markdown(f"**Focus:** {persona['focus']}")
                st.markdown("---")
                st.markdown(roadmap_text)

        os.remove(temp_pdf.name)
    else:
        st.warning("⚠️ Please upload a resume and enter a job role.")
