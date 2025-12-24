# multi_persona_roadmap_app.py
import streamlit as st
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import re
from career_roadmap_generator import extract_resume_skills, GOOGLE_API_KEY
from multi_persona_roadmap_generator import generate_persona_roadmaps, PERSONAS
from crewai.llm import LLM
import tempfile
import os
import traceback

# -------------------- Graph Helper --------------------
def visual_graph_view(roadmap_text, persona_name):
    """Generates and displays an interactive graph for a given roadmap text."""
    # Parse roadmap into milestones and explanations
    steps = []
    for line in roadmap_text.split("\n"):
        if line.strip():
            # Split by first ":" to separate milestone and explanation
            parts = re.split(r":", line, maxsplit=1)
            if len(parts) == 2:
                # Basic cleanup
                milestone = parts[0].strip().replace("*", "").replace("#", "")
                explanation = parts[1].strip()
            else:
                milestone = line.strip().replace("*", "").replace("#", "")
                explanation = ""
            
            # Filter out empty or too short lines that aren't steps
            if len(milestone) > 2:
                steps.append((milestone, explanation))

    if not steps:
        st.warning(f"⚠️ Could not parse graph steps for {persona_name}.")
        return

    # Build graph
    G = nx.DiGraph()
    for i, (milestone, explanation) in enumerate(steps):
        G.add_node(i, label=milestone[:20] + "..." if len(milestone)>20 else milestone, title=f"<b>{milestone}</b><br>{explanation}")
        if i > 0:
            G.add_edge(i-1, i)

    # Create pyvis network
    net = Network(height="500px", width="100%", directed=True, bgcolor="#ffffff", font_color="black")
    net.from_nx(G)
    net.repulsion(node_distance=150, central_gravity=0.4, spring_length=120, damping=0.9)

    # Style nodes
    for node in net.nodes:
        node["shape"] = "box"
        node["color"] = {"background": "#4CAF50", "border": "#2E7D32"}
        node["font"] = {"color": "white", "size": 16}

    # Save and render graph
    try:
        tmp_dir = tempfile.gettempdir()
        graph_path = os.path.join(tmp_dir, f"career_roadmap_{persona_name.replace(' ', '_')}.html")
        net.save_graph(graph_path)
        with open(graph_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except Exception as e:
        st.error(f"Graph generation failed: {e}")
        return None

# -------------------- Main Render Function --------------------
def render_page():
    # st.set_page_config(page_title="🌍 Multi-Persona Career Roadmap Generator", layout="wide") # Handled by main_app
    st.header("🎯 Roadmap Generator (Convergent Thinking)")
    st.markdown("Use **Convergent Reasoning** to find the *best path* to a specific job.")

    # -------------------- LLM Initialization --------------------
    # Reuse valid key or default
    llm = LLM(model="gemini/gemini-2.5-flash-lite", api_key=GOOGLE_API_KEY)

    # -------------------- File Upload + Input --------------------
    # Use unique keys for widgets to avoid conflicts with other pages
    uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"], key="convergent_resume")
    job_role = st.text_input("💼 Enter Target Job Role (e.g., Data Scientist, ML Engineer)", key="convergent_job")

    # -------------------- Generate Button --------------------
    if st.button("🚀 Generate Persona-Based Roadmaps", key="convergent_btn"):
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

                with st.spinner("🧠 Generating persona-based roadmaps..."):
                    all_roadmaps = generate_persona_roadmaps(resume_skills, job_role, llm)

                st.divider()
                st.subheader("🧩 Persona-Based Career Roadmaps")

                # Display all persona roadmaps with Tabs
                persona_names = [p["name"] for p in PERSONAS]
                tabs = st.tabs(persona_names)

                for i, tab in enumerate(tabs):
                    persona = PERSONAS[i]
                    name = persona["name"]
                    roadmap_text = all_roadmaps.get(name, "⚠️ No roadmap generated.")
                    
                    with tab:
                        st.info(f"**Focus:** {persona['focus']} | **Goal:** {persona['goal']}")
                        
                        col1, col2 = st.columns([1, 1])
                        
                        with col1:
                            st.markdown("### 📝 Text Roadmap")
                            st.markdown(roadmap_text)
                        
                        with col2:
                            st.markdown("### 🕸️ Interactive Graph")
                            html_graph = visual_graph_view(roadmap_text, name)
                            if html_graph:
                                components.html(html_graph, height=520, scrolling=True)

            except Exception as e:
                st.error("❌ An error occurred while generating roadmaps.")
                st.code(traceback.format_exc())

            finally:
                if uploaded_file and os.path.exists(temp_pdf.name):
                    os.remove(temp_pdf.name)
        else:
            st.warning("⚠️ Please upload a resume and enter a target job role.")

if __name__ == "__main__":
    st.set_page_config(page_title="Convergent Roadmap", layout="wide")
    render_page()
