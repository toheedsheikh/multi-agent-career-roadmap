# multi_persona_roadmap_app.py
import streamlit as st
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import re
from career_roadmap_generator import extract_resume_skills
from config import GOOGLE_API_KEY
from multi_persona_roadmap_generator import generate_persona_roadmaps, PERSONAS
from crewai.llm import LLM
import tempfile
import os
import traceback

# -------------------- Graph Helper --------------------
# -------------------- Graph Helper --------------------
def visual_graph_view(roadmap_text, persona_name):
    """Generates and displays an interactive graph for a given roadmap text (Enhanced Styling)."""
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
    
    # Add Start Node
    G.add_node("START", label="Start Journey", title="Begin your career path", group="start")

    last_milestone_id = "START"

    for i, (milestone, explanation) in enumerate(steps):
        milestone_id = f"M_{i}"
        explanation_id = f"E_{i}"

        # Add Milestone Node (Main Step)
        # label cut off for visibility
        short_label = milestone[:25] + "..." if len(milestone) > 25 else milestone
        G.add_node(milestone_id, label=short_label, title=milestone, group="milestone")
        
        # Connect previous milestone to this one
        G.add_edge(last_milestone_id, milestone_id)
        last_milestone_id = milestone_id

        # Add Explanation Node (Detail) - only if explanation exists
        if explanation:
            short_exp = explanation[:20] + "..." if len(explanation) > 20 else explanation
            G.add_node(explanation_id, label=short_exp, title=explanation, group="explanation")
            # Connect Milestone -> Explanation
            G.add_edge(milestone_id, explanation_id)

    # Create pyvis network
    net = Network(height="600px", width="100%", directed=True, bgcolor="#ffffff", font_color="black")
    net.from_nx(G)
    
    # Physics options for better spacing
    net.repulsion(node_distance=200, central_gravity=0.1, spring_length=150, damping=0.95)

    # Specific Group Styling
    # We define groups so PyVis handles coloring automatically or we can override manually
    for node in net.nodes:
        group = node.get("group", "milestone")
        node["shape"] = "box"
        node["font"] = {"size": 16, "face": "courier"}
        node["shadow"] = True
        
        if group == "start":
            node["color"] = {"background": "#FF5722", "border": "#E64A19"} # Orange/Red
            node["font"] = {"color": "white", "size": 20}
            node["shape"] = "circle"
        elif group == "milestone":
            node["color"] = {"background": "#1E88E5", "border": "#1565C0"} # Blue
            node["font"] = {"color": "white"}
        elif group == "explanation":
            node["color"] = {"background": "#FFF9C4", "border": "#FBC02D"} # Light Yellow
            node["font"] = {"color": "#333333", "size": 12}
            node["shape"] = "ellipse" # Different shape for details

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

                    try:
                        resume_skills = extract_resume_skills(temp_pdf.name, llm)
                    except ValueError as ve:
                        st.error(str(ve))
                        st.stop()
                        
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
