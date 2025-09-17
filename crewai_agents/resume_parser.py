# resume_parser.py
from crewai import Agent, Task, Crew
from crewai.llm import LLM
import PyPDF2

GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"

# Load Gemini through LiteLLM
gemini = LLM(
    model="gemini/gemini-1.5-flash",
    api_key=GOOGLE_API_KEY
)

# Step 1: Extract text from a PDF resume
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

# Step 2: Define Resume Parsing Agent
resume_parser_agent = Agent(
    role="Resume Parser",
    goal="Extract structured information from resumes (name, email, phone, education, experience, skills).",
    backstory="You are an expert in parsing resumes and converting unstructured text into structured data.",
    llm=gemini
)

# Step 3: Load a sample resume PDF
resume_text = extract_text_from_pdf("sample_resume.pdf")

# Step 4: Define parsing task
task = Task(
    description=f"Parse the following resume text and extract:\n\n{resume_text}\n\n"
                "Return the result as JSON with keys: name, email, phone, education, experience, skills.",
    expected_output="A JSON object with structured resume data.",
    agent=resume_parser_agent
)

# Step 5: Create Crew
crew = Crew(
    agents=[resume_parser_agent],
    tasks=[task]
)

# Step 6: Run the parsing pipeline
result = crew.kickoff()
print("Parsed Resume Data:\n", result)
