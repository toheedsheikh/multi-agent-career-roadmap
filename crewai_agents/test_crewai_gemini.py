# test_crewai_gemini.py
from crewai import Agent, Task, Crew
from crewai.llm import LLM
import os
from langchain_google_genai import ChatGoogleGenerativeAI


GOOGLE_API_KEY = "REMOVED"

# Wrap Gemini in LiteLLM interface for CrewAI
gemini = LLM(
    model="gemini/gemini-1.5-flash",   # ✅ must use format provider/model
    api_key=GOOGLE_API_KEY
)

# Define Agent
skill_analyst = Agent(
    role="Skill Analyst",
    goal="Identify skills from resumes.",
    backstory="You are an expert in extracting structured skills from resumes.",
    llm=gemini
)

# Define Task
task1 = Task(
    description="Extract technical skills from the resume text: 'Python, FastAPI, CrewAI, Google Gemini, Machine Learning, SQL.'",
    expected_output="A structured list of identified skills.",   # ✅ REQUIRED
    agent=skill_analyst
)

# Define Crew
crew = Crew(
    agents=[skill_analyst],
    tasks=[task1]
)

# Run Crew
result = crew.kickoff()
print("Result:", result)
