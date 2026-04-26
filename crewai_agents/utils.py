import PyPDF2
from crewai import Agent, Task, Crew

def extract_text_from_pdf(file_or_path):
    """
    Extracts text from an uploaded file object or a string path.
    """
    text = ""
    # if it's a file path string
    if isinstance(file_or_path, str):
        with open(file_or_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
    else:
        # assume it's a file-like object
        reader = PyPDF2.PdfReader(file_or_path)
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text.strip()

def extract_resume_skills(pdf_path_or_file, llm):
    """
    Extracts structured technical and soft skills from a resume.
    Universal function used by multiple generators.
    """
    resume_text = extract_text_from_pdf(pdf_path_or_file)

    if not resume_text or len(resume_text.strip()) < 50:
        raise ValueError("The uploaded document does not contain enough readable text.")

    skill_agent = Agent(
        role="Skill Extractor",
        goal="Extract all skills (technical and soft) from a resume in a structured list.",
        backstory="You are an expert in resume parsing and identifying a candidate's skills accurately.",
        llm=llm,
    )

    task = Task(
        description=f"Extract all the skills from the following resume:\n\n{resume_text}\n\n"
                    "IMPORTANT: If the text appears to be gibberish, severely malformed, or does not resemble a valid profile/resume, "
                    "return EXACTLY the string 'ERROR_INVALID_RESUME' and nothing else.\n\n"
                    "Otherwise, return a clear structured list of skills (technical + soft).",
        expected_output="A list of skills, or 'ERROR_INVALID_RESUME' if the input is gibberish.",
        agent=skill_agent,
    )

    crew = Crew(agents=[skill_agent], tasks=[task])
    result = crew.kickoff()

    if "ERROR_INVALID_RESUME" in result.raw:
        raise ValueError("The provided content appears to be gibberish or invalid. Please upload a real resume.")

    return result.raw
