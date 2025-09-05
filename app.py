# app.py
import streamlit as st
from pyvis.network import Network
import streamlit.components.v1 as components
import tempfile
import os

st.set_page_config(page_title="Tree Roadmap — Multi-Agent Career Prototype", layout="wide")
st.title("🌳 Tree-style Multi-Agent Career Roadmap (Convergent Goal)")

# -----------------------
# Config / Mocked Role DB
# -----------------------
career_roles = {
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Deep Learning"],
    "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Databases"],
    "Product Manager": ["Market Research", "Communication", "Agile", "Roadmapping", "Analytics"]
}

# Agent persona list and colors
AGENTS = [
    ("Agent 1 — Skill-Focused", "#7fc97f"),
    ("Agent 2 — Course-Oriented", "#beaed4"),
    ("Agent 3 — Experience-Driven", "#fdc086"),
]

# -----------------------
# UI Inputs
# -----------------------
resume_text = st.text_area("📄 Paste resume / skills here (or sample):",
                           value="Python, SQL, Data Analysis, Git", height=180)
career_goal = st.selectbox("🎯 Choose target career goal:", list(career_roles.keys()))
selected_agents = st.multiselect("🧭 Show agent(s):", [a[0] for a in AGENTS],
                                 default=[a[0] for a in AGENTS])

if st.button("Generate Tree Roadmaps"):
    # -----------------------
    # Simple skill extraction (keyword match)
    # -----------------------
    required_skills = career_roles[career_goal]
    resume_skills = [s for s in required_skills if s.lower() in resume_text.lower()]
    missing_skills = [s for s in required_skills if s not in resume_skills]

    st.markdown("### 🔎 Resume vs Target Role")
    cols = st.columns(2)
    cols[0].metric("Extracted skills", ", ".join(resume_skills) or "—")
    cols[1].metric("Missing skills", ", ".join(missing_skills) or "—")

    # -----------------------
    # Auto-generate agent roadmaps (simple templates)
    # -----------------------
    def gen_skill_focused(missing, present):
        steps = []
        for m in missing:
            steps.append(f"Learn & Practice: {m} (project-based)")
        steps.append("Build capstone integrating key skills")
        steps.append("Publish portfolio & talk about impact")
        steps.append("Interview prep: system & ML design")
        return steps

    def gen_course_oriented(missing, present):
        steps = []
        for m in missing:
            steps.append(f"Complete course/specialization on {m}")
        steps.append("Get certificate(s) & add to profile")
        steps.append("Complete guided capstone (graded)")
        steps.append("Apply to roles with certifications")
        return steps

    def gen_experience_driven(missing, present):
        steps = []
        # if any present skill, suggest lateral entry
        if present:
            steps.append("Find Data-Analyst / Junior role to gain experience")
        else:
            steps.append("Volunteer / Freelance small projects")
        steps.append("Deliver 2+ production impact projects")
        steps.append("Get mentor & network")
        steps.append("Transition into target role via internal move")
        return steps

    agent_templates = {
        AGENTS[0][0]: gen_skill_focused(missing_skills, resume_skills),
        AGENTS[1][0]: gen_course_oriented(missing_skills, resume_skills),
        AGENTS[2][0]: gen_experience_driven(missing_skills, resume_skills),
    }

    # -----------------------
    # Build PyVis directed hierarchical network (single root, single goal)
    # -----------------------
    net = Network(height="700px", width="100%", directed=True)
    net.force_atlas_2based()  # optional, but we'll disable physics later

    # Put one root node
    root_id = "root"
    root_label = "Resume / Current Skills"
    net.add_node(root_id, label=root_label, title="Start: user's current state", color="#f39c12", shape="circle")

    # Single shared goal node
    goal_id = "goal"
    goal_label = f"Goal: {career_goal}"
    net.add_node(goal_id, label=goal_label, title=f"Target role: {career_goal}", color="#ffd700", shape="star")

    # Add agent branches (only for selected agents)
    for agent_name, color in AGENTS:
        if agent_name not in selected_agents:
            continue
        # agent node (acts like a lane header)
        agent_id = f"agent_{agent_name.replace(' ', '_')}"
        net.add_node(agent_id, label=agent_name, title=f"Persona: {agent_name}", color=color, shape="ellipse")
        net.add_edge(root_id, agent_id)  # root -> agent

        steps = agent_templates[agent_name]
        prev_node = agent_id
        for idx, step in enumerate(steps):
            node_id = f"{agent_id}_step_{idx}"
            # make first-level steps slightly larger / different color
            net.add_node(node_id, label=step, title=step, color=color, shape="box")
            net.add_edge(prev_node, node_id)
            prev_node = node_id

        # Connect LAST step of this agent to the single shared goal node (convergence)
        net.add_edge(prev_node, goal_id)

    # -----------------------
    # Hierarchical layout and visual tweaks
    # -----------------------
    # Use vis.js hierarchical layout for a clear top->down tree
    options = """
    var options = {
      "layout": { "hierarchical": { "enabled": true, "direction": "UD", "sortMethod": "directed" } },
      "physics": { "hierarchicalRepulsion": { "nodeDistance": 120 } },
      "nodes": { "font": {"size": 14}, "scaling": {"min": 10, "max": 30} },
      "edges": { "arrows": {"to": {"enabled": true, "scaleFactor": 0.6}} }
    }
    """
    net.set_options(options)
    net.toggle_physics(False)

    # -----------------------
    # Render in Streamlit
    # -----------------------
    tmp_dir = tempfile.gettempdir()
    path_html = os.path.join(tmp_dir, "career_tree_roadmap.html")
    net.save_graph(path_html)

    HtmlFile = open(path_html, "r", encoding="utf-8")
    components.html(HtmlFile.read(), height=720, scrolling=True)

    # -----------------------
    # Also show the text roadmap for each agent for clarity
    # -----------------------
    st.markdown("### 🧾 Agent Roadmaps (text view)")
    for agent_name, color in AGENTS:
        if agent_name not in selected_agents:
            continue
        st.markdown(f"**{agent_name}**")
        for i, step in enumerate(agent_templates[agent_name], start=1):
            st.write(f"{i}. {step}")
        st.write(f"➡️ Converges to: **{goal_label}**")
        st.write("---")

    st.success("Tree roadmap generated — single Goal node used for convergence.")
