# career_roadmap_graph_app.py
import streamlit as st
from pyvis.network import Network
import networkx as nx
from career_roadmap_generator import extract_resume_skills, generate_linear_roadmap, GOOGLE_API_KEY
from crewai.llm import LLM
import tempfile
import os

# Initialize LLM
llm = LLM(model="gemini/gemini-1.5-flash", api_key=GOOGLE_API_KEY)

st.set_page_config(page_title="Interactive Career Roadmap", layout="wide")
st.title("🗺️ Interactive Career Roadmap")

# Upload Resume
uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])
job_role = st.text_input("💼 Enter Target Job Role (e.g., Data Scientist, ML Engineer)")

if st.button("Generate Interactive Roadmap"):
    if uploaded_file and job_role:
        with st.spinner("Extracting skills... ⏳"):
            # Save uploaded file temporarily
            temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            temp_pdf.write(uploaded_file.read())
            temp_pdf.close()
            
            # Extract skills
            resume_skills = extract_resume_skills(temp_pdf.name, llm)
            st.subheader("✅ Extracted Skills")
            st.markdown(resume_skills)

        with st.spinner("Generating linear roadmap... 🛤️"):
            roadmap_text = generate_linear_roadmap(resume_skills, job_role, llm)
            st.subheader("📌 Linear Career Roadmap (Text)")
            st.markdown(roadmap_text)

        # ----------------- Build Interactive Graph -----------------
        st.subheader("🌐 Interactive Roadmap Graph")
        # Parse the roadmap into steps
        steps = [step.strip() for step in roadmap_text.split("\n") if step.strip() != ""]
        if len(steps) == 0:
            st.warning("No roadmap steps found!")
        else:
            # Build graph
            G = nx.DiGraph()
            for i, step in enumerate(steps):
                G.add_node(i, label=step.split(":")[0], title=step)
                if i > 0:
                    G.add_edge(i-1, i)

            # Create pyvis network
            net = Network(height="600px", width="100%", directed=True)
            net.from_nx(G)
            net.repulsion(node_distance=150, central_gravity=0.3)

            # Save and load HTML
            tmp_dir = tempfile.gettempdir()
            graph_path = os.path.join(tmp_dir, "career_roadmap.html")
            net.save_graph(graph_path)

            st.components.v1.html(open(graph_path, 'r', encoding='utf-8').read(), height=650)
    else:
        st.warning("⚠️ Please upload a resume and enter a target job role.")
