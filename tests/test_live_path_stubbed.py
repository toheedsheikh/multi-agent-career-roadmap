"""Runs the non-demo code path with a fake model.

crewai, the Agent/Task/Crew objects, our prompts, the parsing and the Streamlit pages all run for real.
Only litellm's network call is replaced, so there is no API key and no network. This proves the wiring,
not that Gemini's real answers parse. tests/test_live.py is the one that needs a key.
"""
from pathlib import Path

import litellm
import pytest
from streamlit.testing.v1 import AppTest

from roadmap import advisors, config, demo, skills
from roadmap.personas import PERSONAS

APP = str(Path(__file__).resolve().parent.parent / "app.py")

PROMPTS = []


def fake_model_answer(prompt: str) -> str:
    """Roughly what Gemini tends to send back, including markdown noise."""
    if "Extract all the skills" in prompt:
        return "**Technical**\n- Python\n- SQL\n\n**Soft**\n- Communication"
    if "Summarize the following resume" in prompt:
        return "* Python and SQL\n* Built small Flask tools\n* Learns quickly"
    if "Candidate Skills" in prompt:  # roadmap request
        return ("Here is your roadmap:\n\n**1. Learn the basics:** Python and SQL refresher\n"
                "**2. Build a project:** something end to end\n\n3. Deploy it\n   - on a small VPS\n"
                "4. **Apply** to ten roles: tailor the resume\n")
    if "Candidate skills" in prompt:  # gap analysis
        return "### Matching skills\n- Python\n\n### Missing skills\n| Skill | Priority |\n| --- | --- |\n| MLOps | High |"
    if "CAREER_GOAL" in prompt:  # advisor
        return ("**CAREER_GOAL:** Data Engineer\n**REASON:** Fits the SQL background.\n**ROADMAP:**\n"
                "1. **Learn Airflow** : orchestrate a pipeline\n2. Build a warehouse model : star schema\n"
                "3. Ship a project : with tests\n")
    raise AssertionError("unexpected prompt:\n" + prompt[:200])


@pytest.fixture(autouse=True)
def live_path_with_fake_model(monkeypatch):
    PROMPTS.clear()
    monkeypatch.setattr(config, "DEMO", False)
    monkeypatch.setattr(config, "GOOGLE_API_KEY", "not-a-real-key")
    real_completion = litellm.completion

    def completion(*args, **kwargs):
        prompt = "\n".join(str(m.get("content", "")) for m in kwargs.get("messages", []))
        PROMPTS.append(prompt)
        return real_completion(*args, mock_response=fake_model_answer(prompt), **kwargs)

    monkeypatch.setattr(litellm, "completion", completion)


def test_functions_use_crewai_and_parse_the_answers():
    extracted = skills.extract_skills(demo.SAMPLE_RESUME)
    assert "Python" in extracted
    adv = advisors.run_advisor(PERSONAS[0], "summary", "data")
    assert adv["goal"] == "Data Engineer"
    assert [s["title"] for s in adv["steps"]] == ["Learn Airflow", "Build a warehouse model", "Ship a project"]
    road = advisors.build_roadmap(PERSONAS[1], extracted, "Data Analyst", "dashboards")
    assert [s["title"] for s in road["steps"]] == ["Learn the basics", "Build a project", "Deploy it", "Apply to ten roles"]
    assert "on a small VPS" in road["steps"][2]["detail"]
    assert "Missing skills" in advisors.analyze_gap(extracted, "ML Engineer")


def test_prompts_carry_the_goal_the_interests_and_the_persona():
    advisors.build_all_roadmaps("Python", "Data Analyst", "dashboards")
    roadmap_prompts = [p for p in PROMPTS if "Target Job Role" in p]
    assert len(roadmap_prompts) == 4
    assert all("Data Analyst" in p and "dashboards" in p for p in roadmap_prompts)
    for persona in PERSONAS:
        assert any(persona["backstory"][:40] in p for p in roadmap_prompts)


def _open(page):
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio[0].set_value(page).run()
    at.radio[0].set_value("Paste text").run()
    next(b for b in at.button if b.label == "Fill with a sample resume").click().run()
    return at


def test_discover_page_end_to_end():
    at = _open("Discover careers")
    at.text_area[1].set_value("data and tools").run()
    next(b for b in at.button if b.label == "Ask the four advisors").click().run()
    assert not at.exception, at.exception
    assert not at.error, [e.value for e in at.error]
    assert len(at.tabs) == 4
    assert sum("Data Engineer" in m.value for m in at.markdown) >= 4  # one card per advisor


def test_plan_page_end_to_end():
    at = _open("Plan toward a goal")
    at.text_area[1].set_value("data and tools").run()
    at.text_input[0].set_value("Data Analyst").run()
    next(b for b in at.button if b.label == "Build the roadmaps").click().run()
    assert not at.exception, at.exception
    assert not at.error, [e.value for e in at.error]
    assert len(at.tabs) == 4
    assert any("Data Analyst" in s.value for s in at.subheader)


def test_gap_page_end_to_end():
    at = _open("Gap analysis")
    at.text_input[0].set_value("Machine Learning Engineer").run()
    next(b for b in at.button if b.label == "Analyze").click().run()
    assert not at.exception, at.exception
    assert not at.error, [e.value for e in at.error]
    assert any("Missing skills" in m.value for m in at.markdown)
