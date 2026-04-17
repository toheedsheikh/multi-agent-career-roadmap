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
GOOGLE_API_KEY = "REMOVED"
DEFAULT_MODEL = "gemini/gemini-2.5-flash-lite"

def extract_text_from_pdf(uploaded_file) -> str:
    """Extracts text from uploaded PDF."""
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        t = page.extract_text()
        if t:
            text += t + "\n"
    return text.strip()

def retry_with_backoff(fn, attempts=4, base_delay=1.0):
    """Generic retry wrapper with jittered exponential backoff."""
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:
            sleep = base_delay * (2 ** i) + random.random() * 0.5
            time.sleep(sleep)
    raise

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
