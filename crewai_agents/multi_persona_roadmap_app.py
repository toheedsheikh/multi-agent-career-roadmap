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
        st.warning(f"⚠️ Could not parse graph steps for {persona_name}.")
        return

    # Build graph
    G = nx.DiGraph()
    G.add_node("START", label="Start Journey", title="Begin your career path", group="start")

    last_milestone_id = "START"

    for i, (milestone, explanation) in enumerate(steps):
        milestone_id = f"M_{i}"

        # Clean label for visually small box
        short_label = milestone[:30] + "..." if len(milestone) > 30 else milestone
        
        # Combine full header + explanation as markdown format for PyVis hover title
        full_title = f"{milestone}\n\n{explanation}"
        
        G.add_node(milestone_id, label=short_label, title=full_title, group="milestone")
        G.add_edge(last_milestone_id, milestone_id)
        last_milestone_id = milestone_id

    # Create pyvis network
    net = Network(height="600px", width="100%", directed=True, bgcolor="#fafafa", font_color="#1f2937")
    net.from_nx(G)
    
    # Physics & Layout options for roadmap.sh style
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

    # Specific Group Styling
    for node in net.nodes:
        group = node.get("group", "milestone")
        node["shape"] = "box"
        node["margin"] = 15
        node["borderWidth"] = 2
        node["shadow"] = {"enabled": True, "color": "rgba(0,0,0,0.1)", "size": 8, "x": 0, "y": 4}
        
        if group == "start":
            node["color"] = {"background": "#f97316", "border": "#ea580c"} 
            node["font"] = {"color": "white", "size": 18, "face": "system-ui, -apple-system, sans-serif", "bold": True}
        elif group == "milestone":
            node["color"] = {"background": "#ffffff", "border": "#2563eb"} 
            node["font"] = {"color": "#1e293b", "size": 16, "face": "system-ui, -apple-system, sans-serif", "bold": True}
        elif group == "explanation":
            node["color"] = {"background": "#fef3c7", "border": "#f59e0b", "borderWidth": 1} 
            node["font"] = {"color": "#475569", "size": 12, "face": "system-ui, -apple-system, sans-serif"}
            node["margin"] = 10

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
