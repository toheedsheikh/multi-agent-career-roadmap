"""The three things the app does: advisors (divergent), roadmaps (convergent), gap analysis."""
from .llm import run_task
from .parsing import parse_advisor_output, parse_roadmap
from .personas import PERSONAS


def run_advisor(persona, resume_summary, interests):
    """One persona picks a career goal for the candidate and lays out a path to it."""
    prompt = f"""
You are the '{persona['name']}'.

Context:
- Candidate interests: {interests}
- Resume summary: {resume_summary}

Your focus: {persona['focus']}

TASKS:
1. Suggest the single best career goal for this individual (e.g., Data Scientist, Web Developer, Product Manager, etc.).
2. Explain briefly WHY this goal fits your perspective.
3. Provide a 5-8 step linear ROADMAP to reach that career goal, including learning topics, experience milestones, and certifications if needed.

Format strictly as:
CAREER_GOAL: <career name>
REASON: <1-2 line reasoning>
ROADMAP:
1. <step> : <why>
2. <step> : <why>
...
"""
    raw = run_task(
        f"advisor:{persona['name']}",
        role=persona["name"],
        goal=persona["goal"],
        backstory=persona["backstory"],
        description=prompt,
        expected_output="CAREER_GOAL, REASON, and ROADMAP (numbered list)",
    )
    result = parse_advisor_output(raw)
    result.update(persona=persona["name"], raw=raw)
    return result


def run_all_advisors(resume_summary, interests, on_progress=None):
    results = []
    for i, persona in enumerate(PERSONAS):
        results.append(run_advisor(persona, resume_summary, interests))
        if on_progress:
            on_progress(i + 1, len(PERSONAS), persona["name"])
    return results


def build_roadmap(persona, resume_skills, job_role, interests=""):
    """One persona's roadmap to the goal the user picked. Every persona gets the same goal."""
    raw = run_task(
        f"roadmap:{persona['name']}",
        role=f"{persona['name']} Roadmap Generator",
        goal=persona["goal"],
        backstory=persona["backstory"],
        description=(
            f"Candidate Skills:\n{resume_skills}\n\n"
            + (f"Candidate interests: {interests}\n\n" if interests else "")
            + f"Target Job Role: {job_role}\n\n"
            f"Persona Focus: {persona['focus']}\n\n"
            "Instructions:\n"
            "1. Generate a numbered linear roadmap to reach the target job.\n"
            "2. Each step should have a clear milestone and explanation.\n"
            "3. Keep tone and structure consistent with persona's learning style.\n"
            "4. Be concise, clear, and motivational."
        ),
        expected_output="A numbered roadmap with milestones and explanations tailored to the persona.",
    )
    return {"persona": persona["name"], "raw": raw, "steps": parse_roadmap(raw)}


def build_all_roadmaps(resume_skills, job_role, interests="", on_progress=None):
    results = []
    for i, persona in enumerate(PERSONAS):
        results.append(build_roadmap(persona, resume_skills, job_role, interests))
        if on_progress:
            on_progress(i + 1, len(PERSONAS), persona["name"])
    return results


def analyze_gap(resume_skills, job_role):
    return run_task(
        "gap",
        role="Gap Analyst",
        goal="Identify skill alignment and gaps for a given job role.",
        backstory=(
            "You are a senior career advisor who understands industry job expectations and provides "
            "candidates with detailed feedback on how their skills match or miss the requirements of a job role."
        ),
        description=(
            f"Candidate skills:\n{resume_skills}\n\n"
            f"Job role: {job_role}\n\n"
            "1. Identify the **required skills** generally expected for this job role.\n"
            "2. Compare candidate's skills with required skills.\n"
            "3. Provide a detailed structured response including:\n"
            "   - Matching skills\n"
            "   - Missing skills (gaps)\n"
            "   - Priority of each missing skill (High/Medium/Low)\n"
            "   - Actionable learning suggestions and resources\n"
            "   - A short summary of the candidate's readiness for this job role."
        ),
        expected_output="A detailed structured analysis with skills alignment, missing skills, priority, and learning plan.",
    )
