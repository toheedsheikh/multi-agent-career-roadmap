# resume_gap_analysis.py
import PyPDF2
from crewai import Agent, Task, Crew
from crewai.llm import LLM

from config import GOOGLE_API_KEY
from utils import extract_resume_skills


# -------------------- GAP ANALYST --------------------
def analyze_gap(resume_skills, job_role, llm):
    gap_agent = Agent(
        role="Gap Analyst",
        goal="Identify skill alignment and gaps for a given job role.",
        backstory="You are a senior career advisor who understands industry job expectations "
                  "and provides candidates with detailed feedback on how their skills match "
                  "or miss the requirements of a job role.",
        llm=llm,
    )

    task = Task(
        description=(
            f"Candidate skills:\n{resume_skills}\n\n"
            f"Job role: {job_role}\n\n"
            "1. Identify the **required skills** generally expected for this job role.\n"
            "2. Compare candidate’s skills with required skills.\n"
            "3. Provide a detailed structured response including:\n"
            "   - Matching skills\n"
            "   - Missing skills (gaps)\n"
            "   - Priority of each missing skill (High/Medium/Low)\n"
            "   - Actionable learning suggestions and resources\n"
            "   - A short summary of the candidate’s readiness for this job role."
        ),
        expected_output="A detailed structured analysis with skills alignment, missing skills, priority, and learning plan.",
        agent=gap_agent,
    )

    crew = Crew(agents=[gap_agent], tasks=[task])
    result = crew.kickoff()

    return result.raw


# -------------------- MAIN --------------------
if __name__ == "__main__":
    llm = LLM(model="gemini/gemini-1.5-flash", api_key=GOOGLE_API_KEY)

    resume_pdf = r"C:\\Users\\user\\Major Project\\resume.pdf"
    job_role = "Machine Learning Engineer"  # example

    resume_skills = extract_resume_skills(resume_pdf, llm)
    print("=== Extracted Resume Skills ===")
    print(resume_skills)

    gap_result = analyze_gap(resume_skills, job_role, llm)
    print("\n=== Detailed Gap Analysis ===")
    print(gap_result)
