# career_roadmap_generator.py
import PyPDF2
from crewai import Agent, Task, Crew
from crewai.llm import LLM

# API_KEYS = {"alpha11": "REMOVED", "toheed2": "REMOVED", "toheed": "REMOVED"}
# GOOGLE_API_KEY = API_KEYS["toheed"]
GOOGLE_API_KEY = "REMOVED" #"REMOVED" #My - "REMOVED" #"REMOVED"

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
        goal="Extract all skills from resumes in a structured list.",
        backstory="You are an expert in parsing resumes and identifying both technical and soft skills.",
        llm=llm,
    )

    task = Task(
        description=f"Extract all the skills from the following resume:\n\n{resume_text}",
        expected_output="A clear structured list of skills (technical + soft).",
        agent=skill_agent,
    )

    crew = Crew(agents=[skill_agent], tasks=[task])
    result = crew.kickoff()

    return result.raw

# -------------------- ROADMAP GENERATOR --------------------
def generate_linear_roadmap(resume_skills, job_role, llm):
    """
    Generates a linear career roadmap:
    - Each step is a skill or milestone to acquire.
    - Each step includes an explanation of why it is chosen.
    """

    roadmap_agent = Agent(
        role="Roadmap Generator",
        goal="Create a linear career roadmap from current skills to the target job role.",
        backstory="You are an expert career strategist. Your job is to generate a step-by-step learning path for a candidate, "
                  "starting from their current skills and ending at the desired job. Each step should include a clear explanation "
                  "of why it is important for reaching the target role.",
        llm=llm,
    )

    task = Task(
        description=(
            f"Candidate skills:\n{resume_skills}\n\n"
            f"Target job role: {job_role}\n\n"
            "Instructions:\n"
            "1. Identify the skills or knowledge the candidate needs to acquire in a sequential manner.\n"
            "2. Each step should be written as a milestone with a brief explanation of why it is necessary.\n"
            "3. Provide the roadmap in a clear numbered list format, from first step to last (target job achieved).\n"
            "4. Keep the roadmap concise and easy to present."
        ),
        expected_output="A numbered linear roadmap of steps/milestones with explanations for each step.",
        agent=roadmap_agent,
    )

    crew = Crew(agents=[roadmap_agent], tasks=[task])
    result = crew.kickoff()

    return result.raw

# -------------------- MAIN --------------------
if __name__ == "__main__":
    llm = LLM(model="gemini/gemini-1.5-flash", api_key=GOOGLE_API_KEY)

    resume_pdf = r"C:\\Users\\user\\Major Project\\resume.pdf"
    job_role = "Machine Learning Engineer"  # example

    # Extract skills
    resume_skills = extract_resume_skills(resume_pdf, llm)
    print("=== Extracted Resume Skills ===")
    print(resume_skills)

    # Generate linear roadmap
    roadmap_result = generate_linear_roadmap(resume_skills, job_role, llm)
    print("\n=== Linear Career Roadmap ===")
    print(roadmap_result)
