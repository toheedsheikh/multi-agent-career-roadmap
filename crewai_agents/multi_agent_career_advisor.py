import os
import time
import random
import traceback
import PyPDF2
import streamlit as st
from typing import Dict, Any, List
from crewai import Agent, Task, Crew
from crewai.llm import LLM

# -------------------- Setup --------------------
from config import GOOGLE_API_KEY, DEFAULT_MODEL

from utils import extract_text_from_pdf

import tempfile
import networkx as nx
from pyvis.network import Network

def visual_divergent_graph_view(persona_name, roadmap_steps):
    """Generates and displays an interactive graph for the divergent roadmap steps."""
    if not roadmap_steps:
        return

    G = nx.DiGraph()
    G.add_node("START", label="Start Journey", title="Begin your career path", group="start")

    last_id = "START"
    for i, step_dict in enumerate(roadmap_steps):
        m_id = f"M_{i}"
        step_text = step_dict.get("step", f"Step {i+1}")
        why_text = step_dict.get("why", "")
        
        short_label = step_text[:30] + "..." if len(step_text) > 30 else step_text
        full_title = f"{step_text}\n\n{why_text}"
        
        G.add_node(m_id, label=short_label, title=full_title, group="milestone")
        G.add_edge(last_id, m_id)
        last_id = m_id

    net = Network(height="500px", width="100%", directed=True, bgcolor="#fafafa", font_color="#1f2937")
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

    for node in net.nodes:
        group = node.get("group", "milestone")
        node["shape"] = "box"
        node["margin"] = 15
        node["borderWidth"] = 2
        node["shadow"] = {"enabled": True, "color": "rgba(0,0,0,0.1)", "size": 8, "x": 0, "y": 4}
        
        if group == "start":
            node["color"] = {"background": "#f97316", "border": "#ea580c"} 
            node["font"] = {"color": "white", "size": 18, "face": "system-ui, -apple-system, sans-serif", "bold": True}
        else:
            node["color"] = {"background": "#ffffff", "border": "#2563eb"} 
            node["font"] = {"color": "#1e293b", "size": 16, "face": "system-ui, -apple-system, sans-serif", "bold": True}

    try:
        tmp_dir = tempfile.gettempdir()
        safe_name = "".join([c if c.isalnum() else "_" for c in persona_name])
        graph_path = os.path.join(tmp_dir, f"div_roadmap_{safe_name}.html")
        net.save_graph(graph_path)
        with open(graph_path, 'r', encoding='utf-8') as f:
            html_data = f.read()
        st.components.v1.html(html_data, height=550)
    except Exception as e:
        st.error(f"Failed to render graph: {e}")

def retry_with_backoff(fn, attempts=4, base_delay=1.0):
    """Generic retry wrapper with jittered exponential backoff."""
    last_exception = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:
            last_exception = e
            sleep = base_delay * (2 ** i) + random.random() * 0.5
            time.sleep(sleep)
    if last_exception:
        raise last_exception

# -------------------- Persona Definitions --------------------
PERSONAS = [
    {
        "name": "Analyst",
        "goal": "Maximize the reuse of existing competencies while minimizing unnecessary upskilling.",
        "backstory": "Conservative, efficiency-driven, resource-aware. You identify transferable skills, highlight precise skill gaps relative to target roles, and construct pathways that require minimal redundant effort.",
        "focus": "Transferable skills, minimal gaps, gradual upskilling, and strong skill overlap."
    },
    {
        "name": "Passion Coach",
        "goal": "Prioritize intrinsic motivation and long-term engagement.",
        "backstory": "Creative, exploratory, user-centered. You consider the user's interests and preferences when constructing career pathways.",
        "focus": "Interest alignment, engagement, interest-driven projects, and learning."
    },
    {
        "name": "Strategist",
        "goal": "Focus on long-term viability and market relevance.",
        "backstory": "Trend-aware, stability-focused. You evaluate potential career roles in terms of demand, growth potential, and resilience to technological change.",
        "focus": "Market demand, future-proofing, and specialized, niche-oriented paths."
    },
    {
        "name": "Accelerator",
        "goal": "Minimize time to initial employment or income generation.",
        "backstory": "Fast-paced, pragmatic. You focus on high-impact skills, entry-level opportunities, and accelerated preparation strategies.",
        "focus": "High-impact skills, speed, bootcamp-style learning, and compressed timelines."
    }
]

# -------------------- Skill Extractor --------------------
def extract_resume_summary(resume_text: str, llm: LLM) -> str:
    """Summarizes resume to key skills and experience."""
    def run_task():
        agent = Agent(
            role="Resume Skill Extractor",
            goal="Extract the core skills, experience, and strengths from a resume text.",
            backstory="Expert at summarizing candidate profiles into short, skill-based summaries.",
            llm=llm,
        )
        task = Task(
            description=f"Summarize the following resume into 3 short bullet points focusing on technical, analytical, and soft skills:\n\n{resume_text}",
            expected_output="3 concise bullet points summarizing key skills and strengths.",
            agent=agent,
        )
        crew = Crew(agents=[agent], tasks=[task])
        return crew.kickoff().raw
    return retry_with_backoff(run_task)

# -------------------- Persona Runner --------------------
def run_persona(persona: Dict[str, Any], resume_summary: str, interests: str, llm: LLM) -> Dict[str, Any]:
    """Each persona gives career goal + reasoning + roadmap."""
    def run_task():
        agent = Agent(
            role=persona["name"],
            goal=persona["goal"],
            backstory=persona["backstory"],
            llm=llm,
        )
        prompt = f"""
You are the '{persona['name']}'.

Context:
- Candidate interests: {interests}
- Resume summary: {resume_summary}

Your focus: {persona['focus']}

TASKS:
1. Suggest the single best career goal for this individual (e.g., Data Scientist, Web Developer, Product Manager, etc.).
2. Explain briefly WHY this goal fits your perspective.
3. Provide a 5–8 step linear ROADMAP to reach that career goal, including learning topics, experience milestones, and certifications if needed.

Format strictly as:
CAREER_GOAL: <career name>
REASON: <1-2 line reasoning>
ROADMAP:
1. <step> : <why>
2. <step> : <why>
...
"""
        task = Task(
            description=prompt,
            expected_output="CAREER_GOAL, REASON, and ROADMAP (numbered list)",
            agent=agent,
        )
        crew = Crew(agents=[agent], tasks=[task])
        return crew.kickoff().raw

    raw = retry_with_backoff(run_task)
    goal, reason, steps = "", "", []
    try:
        lines = raw.splitlines()
        for i, line in enumerate(lines):
            if line.startswith("CAREER_GOAL"):
                goal = line.split(":", 1)[1].strip()
            elif line.startswith("REASON"):
                reason = line.split(":", 1)[1].strip()
            elif line.strip().startswith("ROADMAP"):
                for l in lines[i+1:]:
                    if not l.strip(): continue
                    if l[0].isdigit():
                        parts = l.split(":", 1)
                        step = parts[0].split(".", 1)[1].strip() if "." in parts[0] else parts[0].strip()
                        why = parts[1].strip() if len(parts) > 1 else ""
                        steps.append({"step": step, "why": why})
        if not goal:
            goal = "Undetermined Career (Parsing Failed)"
    except Exception:
        traceback.print_exc()
    return {"persona": persona["name"], "goal": goal, "reason": reason, "roadmap": steps, "raw": raw}

# -------------------- Main Streamlit App --------------------
# -------------------- Main Streamlit App --------------------
def render_page():
    # st.set_page_config(page_title="AI Multi-Agent Career Advisor", layout="wide") # Removed - handled by main_app.py
    st.header("🧭 Multi-Agent Career Advisor (Divergent Thinking)")
    st.write("Upload your **resume** and describe your **interests**. Each AI agent will propose a different career goal and roadmap based on unique thinking styles.")

    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"], key="divergent_resume")
    interests = st.text_area("Describe your interests, passions, or favorite subjects:", key="divergent_interests")

    if st.button("Generate Career Roadmaps", key="divergent_btn"):
        if uploaded_file and interests:
            with st.spinner("🧠 Agents analyzing your profile..."):
                llm = LLM(model=DEFAULT_MODEL, api_key=GOOGLE_API_KEY)
                resume_text = extract_text_from_pdf(uploaded_file)
                if not resume_text or len(resume_text.strip()) < 50:
                    st.error("The uploaded document does not contain enough readable text. Please upload a valid resume.")
                    st.stop()
                    
                resume_summary = extract_resume_summary(resume_text, llm)

                persona_outputs = []
                for persona in PERSONAS:
                    res = run_persona(persona, resume_summary, interests, llm)
                    persona_outputs.append(res)

            st.subheader("🎯 Results")
            for res in persona_outputs:
                with st.expander(f"🤖 {res['persona']}"):
                    st.markdown(f"**Career Goal:** {res['goal']}")
                    st.markdown(f"**Reason:** {res['reason']}")
                    st.markdown("**Roadmap:**")
                    
                    # Layout tabs for visual vs text
                    tab1, tab2 = st.tabs(["🛣️ Interactive Graph", "📄 Text Roadmap"])
                    
                    with tab1:
                        visual_divergent_graph_view(res['persona'], res['roadmap'])
                        
                    with tab2:
                        for s in res['roadmap']:
                            st.markdown(f"- **{s['step']}** — {s['why']}")
                            
                    st.markdown("---")
                    with st.expander("View Raw Agent Output"):
                        st.text(res['raw'])
        else:
             st.warning("Please upload a resume and describe your interests before generating.")

if __name__ == "__main__":
    st.set_page_config(page_title="AI Multi-Agent Career Advisor", layout="wide")
    render_page()
