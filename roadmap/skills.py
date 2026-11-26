from .llm import run_task
from .resume import check_resume_text

INVALID = "ERROR_INVALID_RESUME"


def extract_skills(resume_text: str) -> str:
    """Structured list of technical and soft skills."""
    resume_text = check_resume_text(resume_text)
    raw = run_task(
        "skills",
        role="Skill Extractor",
        goal="Extract all skills (technical and soft) from a resume in a structured list.",
        backstory="You are an expert in resume parsing and identifying a candidate's skills accurately.",
        description=(
            f"Extract all the skills from the following resume:\n\n{resume_text}\n\n"
            f"IMPORTANT: If the text appears to be gibberish, severely malformed, or does not resemble a valid "
            f"profile/resume, return EXACTLY the string '{INVALID}' and nothing else.\n\n"
            "Otherwise, return a clear structured list of skills (technical + soft)."
        ),
        expected_output=f"A list of skills, or '{INVALID}' if the input is gibberish.",
    )
    if INVALID in raw:
        raise ValueError("That does not look like a real resume. Try another file or paste the text.")
    return raw


def summarize_resume(resume_text: str) -> str:
    """Three short bullets, used as context for the advisors."""
    resume_text = check_resume_text(resume_text)
    return run_task(
        "summary",
        role="Resume Skill Extractor",
        goal="Extract the core skills, experience, and strengths from a resume text.",
        backstory="Expert at summarizing candidate profiles into short, skill-based summaries.",
        description=(
            "Summarize the following resume into 3 short bullet points focusing on technical, "
            f"analytical, and soft skills:\n\n{resume_text}"
        ),
        expected_output="3 concise bullet points summarizing key skills and strengths.",
    )
