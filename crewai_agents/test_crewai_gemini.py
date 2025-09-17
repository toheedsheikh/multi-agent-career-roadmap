# test_crewai_gemini.py
from crewai import Agent, Task, Crew
from crewai.llm import LLM
import PyPDF2
import os

# === Helper Function to Extract PDF Text ===
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

# === Load Resume ===
pdf_path = r"C:\Users\user\Major Project\resume.pdf"  # 🔹 Change path if needed
resume_text = extract_text_from_pdf(pdf_path)

# === Setup Gemini LLM ===
GOOGLE_API_KEY = "REMOVED"

gemini = LLM(
    model="gemini/gemini-1.5-flash",   # ✅ correct format provider/model
    api_key=GOOGLE_API_KEY
)

# === Define Agent ===
skill_analyst = Agent(
    role="Skill Analyst",
    goal="Identify skills from resumes.",
    backstory="You are an expert in extracting structured skills from resumes.",
    llm=gemini
)

# === Define Task ===
task1 = Task(
    description=f"Extract only the **technical skills** from this resume text:\n\n{resume_text}",
    expected_output="Return a structured Python list of identified skills (e.g. ['Python', 'FastAPI', 'SQL']).",
    agent=skill_analyst
)

# === Define Crew ===
crew = Crew(
    agents=[skill_analyst],
    tasks=[task1]
)

# === Run Crew ===
result = crew.kickoff()
print("Extracted Skills:", result)
