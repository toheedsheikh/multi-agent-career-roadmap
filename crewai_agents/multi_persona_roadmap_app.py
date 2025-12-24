# multi_persona_roadmap_app.py
import streamlit as st
from career_roadmap_generator import extract_resume_skills, GOOGLE_API_KEY
from multi_persona_roadmap_generator import generate_persona_roadmaps, PERSONAS
from crewai.llm import LLM
import tempfile
import os
import traceback

# -------------------- Streamlit Setup --------------------
st.set_page_config(page_title="🌍 Multi-Persona Career Roadmap Generator", layout="wide")
st.title("🌍 Multi-Persona Career Roadmap Generator")

# -------------------- LLM Initialization --------------------
@st.cache_resource
def init_llm():
    return LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

llm = init_llm()

# -------------------- File Upload + Input --------------------
uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])
job_role = st.text_input("💼 Enter Target Job Role (e.g., Data Scientist, ML Engineer)")

# -------------------- Generate Button --------------------
if st.button("🚀 Generate Persona-Based Roadmaps"):
    if uploaded_file and job_role:
        try:
            with st.spinner("📑 Extracting skills from resume..."):
                temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
                temp_pdf.write(uploaded_file.read())
                temp_pdf.close()

                resume_skills = extract_resume_skills(temp_pdf.name, llm)
                if not resume_skills.strip():
                    st.error("No skills could be extracted. Please check your resume.")
                    st.stop()

                st.subheader("✅ Extracted Skills")
                st.markdown(f"```\n{resume_skills}\n```")

            with st.spinner("🧠 Generating persona-based roadmaps..."):
                all_roadmaps = generate_persona_roadmaps(resume_skills, job_role, llm)

            st.divider()
            st.subheader("🧩 Persona-Based Career Roadmaps")

            # Display all persona roadmaps in a grid
            cols = st.columns(2)
            for i, persona in enumerate(PERSONAS):
                name = persona["name"]
                roadmap_text = all_roadmaps.get(name, "⚠️ No roadmap generated.")
                with cols[i % 2]:
                    st.markdown(
                        f"<h3 style='color:#4CAF50'>🎯 {name}</h3>",
                        unsafe_allow_html=True
                    )
                    st.markdown(f"**Goal:** {persona['goal']}")
                    st.markdown(f"**Focus:** {persona['focus']}")
                    st.markdown("---")
                    st.markdown(roadmap_text)

        except Exception as e:
            st.error("❌ An error occurred while generating roadmaps.")
            st.code(traceback.format_exc())

        finally:
            if uploaded_file:
                os.remove(temp_pdf.name)
    else:
        st.warning("⚠️ Please upload a resume and enter a target job role.")
