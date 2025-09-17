# resume_skill_extractor.py
from crewai import Agent, Task, Crew
from crewai.llm import LLM
import PyPDF2

GOOGLE_API_KEY = "REMOVED"

# -------------------- PDF READER FUNCTION --------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

# -------------------- CREWAI FUNCTION --------------------
def extract_skills_from_resume(pdf_path):
    resume_text = extract_text_from_pdf(pdf_path)

    gemini = LLM(
        model="gemini/gemini-1.5-flash",
        api_key=GOOGLE_API_KEY
    )

    skill_analyst = Agent(
        role="Skill Analyst",
        goal="Extract technical skills from resumes.",
        backstory="You are an expert recruiter and resume analyzer skilled at identifying key technical skills.",
        llm=gemini
    )

    task1 = Task(
        description=f"Extract all technical skills from the following resume:\n\n{resume_text}",
        expected_output="Return a structured list of technical skills only.",
        agent=skill_analyst
    )

    crew = Crew(
        agents=[skill_analyst],
        tasks=[task1]
    )

    result = crew.kickoff()
    return result

# resume_text = extract_text_from_pdf("C:\\Users\\user\\Major Project\\resume.pdf")
print(extract_skills_from_resume("C:\\Users\\user\\Major Project\\resume.pdf"))