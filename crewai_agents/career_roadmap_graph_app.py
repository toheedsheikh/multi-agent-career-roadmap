# career_roadmap_graph_app.py  - For Interactive Career Roadmap Graph and Visualization
import streamlit as st
from pyvis.network import Network
import networkx as nx
from career_roadmap_generator import extract_resume_skills, generate_linear_roadmap
from config import GOOGLE_API_KEY
from crewai.llm import LLM
import tempfile
import os
import re

# Initialize LLM
llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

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
            try:
                resume_skills = extract_resume_skills(temp_pdf.name, llm)
            except ValueError as ve:
                st.error(str(ve))
                st.stop()
                
            st.subheader("✅ Extracted Skills")
            st.markdown(resume_skills)

        with st.spinner("Generating linear roadmap... 🛤️"):
            roadmap_text = generate_linear_roadmap(resume_skills, job_role, llm)
            st.subheader("📌 Linear Career Roadmap (Text)")
            st.markdown(roadmap_text)

        # ----------------- Build Interactive Graph -----------------
        st.subheader("🌐 Interactive Roadmap Graph")

        # Parse roadmap smartly to group text under parent milestones
        steps = []
        current_milestone = None
        current_explanation = []

        for line in roadmap_text.split("\n"):
            line = line.strip()
            if not line:
                continue
                
            clean_line = re.sub(r'[*#]', '', line).strip()
            # Detect milestone (starts with Milestone: or Numbered list element)
            if clean_line.lower().startswith("milestone:") or (clean_line and clean_line[0].isdigit() and (": " in clean_line or "." in clean_line[:3])):
                if current_milestone:
                    steps.append((current_milestone, "\n".join(current_explanation)))
                
                if clean_line.lower().startswith("milestone:"):
                    current_milestone = clean_line.split(":", 1)[1].strip()
                else:
                    current_milestone = clean_line
                current_explanation = []
            else:
                if current_milestone:
                    current_explanation.append(line)
                    
        if current_milestone:
            steps.append((current_milestone, "\n".join(current_explanation)))

        if not steps:
            # Fallback if AI skips explicit headers
            steps.append(("General Roadmap", roadmap_text))

        if not steps:
            st.warning("⚠️ No roadmap steps found!")
        else:
            # Build graph
            G = nx.DiGraph()
            for i, (milestone, explanation) in enumerate(steps):
                short_label = milestone[:30] + "..." if len(milestone) > 30 else milestone
                full_title = f"{milestone}\n\n{explanation}"
                G.add_node(i, label=short_label, title=full_title)
                if i > 0:
                    G.add_edge(i-1, i)

            # Create pyvis network
            net = Network(height="600px", width="100%", directed=True, bgcolor="#fafafa", font_color="#1f2937")

            # Customize appearance
            net.from_nx(G)
            
            net.set_options("""
            var options = {
              "edges": {
                "color": {"color": "#9ca3af", "inherit": false},
                "smooth": {"type": "cubicBezier", "forceDirection": "vertical", "roundness": 0.4},
                "width": 3,
                "arrows": {"to": {"enabled": true, "scaleFactor": 0.8}}
              },
              "layout": {
                "hierarchical": {
                  "enabled": true,
                  "levelSeparation": 150,
                  "nodeSpacing": 250,
                  "treeSpacing": 250,
                  "direction": "UD",
                  "sortMethod": "directed"
                }
              },
              "physics": {
                "hierarchicalRepulsion": {
                  "nodeDistance": 200,
                  "springLength": 150
                },
                "solver": "hierarchicalRepulsion"
              }
            }
            """)

            # Style nodes
            for node in net.nodes:
                node["shape"] = "box"
                node["color"] = {"background": "#ffffff", "border": "#2563eb"}
                node["font"] = {"color": "#1e293b", "size": 16, "face": "system-ui, -apple-system, sans-serif", "bold": True}
                node["margin"] = 15
                node["borderWidth"] = 2
                node["shadow"] = {"enabled": True, "color": "rgba(0,0,0,0.1)", "size": 8, "x": 0, "y": 4}

            # Save and render graph
            tmp_dir = tempfile.gettempdir()
            graph_path = os.path.join(tmp_dir, "career_roadmap.html")
            net.save_graph(graph_path)

            st.components.v1.html(open(graph_path, 'r', encoding='utf-8').read(), height=650)
    else:
        st.warning("⚠️ Please upload a resume and enter a target job role.")
