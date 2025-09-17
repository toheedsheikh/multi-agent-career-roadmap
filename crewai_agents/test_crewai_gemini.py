# resume_skill_extractor.py
from crewai import Agent, Task, Crew
from crewai.llm import LLM
import PyPDF2  # to read PDF

# ✅ Your Gemini API Key
GOOGLE_API_KEY = "REMOVED"

# -------------------- PDF READER FUNCTION --------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

# Example: replace with your resume path
resume_text = extract_text_from_pdf("C:\\Users\\user\\Major Project\\resume.pdf")

# -------------------- Gemini LLM --------------------
gemini = LLM(
    model="gemini/gemini-1.5-flash",   # provider/model format
    api_key=GOOGLE_API_KEY
)

# -------------------- Agent --------------------
skill_analyst = Agent(
    role="Skill Analyst",
    goal="Extract technical skills from resumes.",
    backstory="You are an expert recruiter and resume analyzer skilled at identifying key technical skills.",
    llm=gemini
)

# -------------------- Task --------------------
task1 = Task(
    description=f"Extract all technical skills from the following resume:\n\n{resume_text}",
    expected_output="Return a structured list of technical skills only.",
    agent=skill_analyst
)

# -------------------- Crew --------------------
crew = Crew(
    agents=[skill_analyst],
    tasks=[task1]
)

# -------------------- Run --------------------
result = crew.kickoff()
print("Extracted Skills:", result)
