# multi_persona_roadmap_generator.py
import PyPDF2
from crewai import Agent, Task, Crew
from crewai.llm import LLM

GOOGLE_API_KEY = "REMOVED" # My - "REMOVED"

# -------------------- PDF READER --------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    return text

# -------------------- SKILL EXTRACTOR --------------------
def extract_resume_skills(pdf_path, llm):
    resume_text = extract_text_from_pdf(pdf_path)
    skill_agent = Agent(
        role="Skill Extractor",
        goal="Extract all skills (technical and soft) from a resume in a structured list.",
        backstory="You are an expert in resume parsing and identifying a candidate's skills accurately.",
        llm=llm,
    )

    task = Task(
        description=f"Extract all the skills from this resume:\n\n{resume_text}",
        expected_output="A clean, structured list of skills (technical + soft).",
        agent=skill_agent,
    )

    crew = Crew(agents=[skill_agent], tasks=[task])
    result = crew.kickoff()
    return result.raw


# -------------------- PERSONAS --------------------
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


# -------------------- MULTI-PERSONA ROADMAP GENERATOR --------------------
def generate_persona_roadmaps(resume_skills, job_role, llm):
    all_roadmaps = {}

    for persona in PERSONAS:
        agent = Agent(
            role=f"{persona['name']} Roadmap Generator",
            goal=persona["goal"],
            backstory=persona["backstory"],
            llm=llm,
        )

        description = (
            f"Candidate Skills:\n{resume_skills}\n\n"
            f"Target Job Role: {job_role}\n\n"
            f"Persona Focus: {persona['focus']}\n\n"
            "Instructions:\n"
            "1. Generate a numbered linear roadmap to reach the target job.\n"
            "2. Each step should have a clear milestone and explanation.\n"
            "3. Keep tone and structure consistent with persona’s learning style.\n"
            "4. Be concise, clear, and motivational."
        )

        task = Task(
            description=description,
            expected_output="A numbered roadmap with milestones and explanations tailored to the persona.",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task])
        result = crew.kickoff()

        all_roadmaps[persona["name"]] = result.raw

    return all_roadmaps


# -------------------- MAIN --------------------
if __name__ == "__main__":
    llm = LLM(model="gemini/gemini-1.5-flash", api_key=GOOGLE_API_KEY)
    resume_pdf = r"C:\\Users\\user\\Major Project\\resume.pdf"
    job_role = "Machine Learning Engineer"

    # Extract skills
    print("Extracting skills...")
    resume_skills = extract_resume_skills(resume_pdf, llm)
    print("\n=== Extracted Skills ===")
    print(resume_skills)

    # Generate roadmaps for all personas
    print("\nGenerating persona-based roadmaps...")
    all_roadmaps = generate_persona_roadmaps(resume_skills, job_role, llm)

    for persona, roadmap in all_roadmaps.items():
        print(f"\n=== {persona} Roadmap ===")
        print(roadmap)
