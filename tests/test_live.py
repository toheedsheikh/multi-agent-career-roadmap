"""Calls the real Gemini API. Skipped unless GOOGLE_API_KEY is set."""
import os

import pytest

from roadmap import advisors, config, demo, skills
from roadmap.personas import PERSONAS

pytestmark = pytest.mark.skipif(not os.getenv("GOOGLE_API_KEY"), reason="no GOOGLE_API_KEY")


@pytest.fixture(autouse=True)
def live(monkeypatch):
    monkeypatch.setattr(config, "DEMO", False)
    monkeypatch.setattr(config, "GOOGLE_API_KEY", os.environ["GOOGLE_API_KEY"])


def test_skills_and_one_advisor():
    summary = skills.summarize_resume(demo.SAMPLE_RESUME)
    assert len(summary) > 20
    result = advisors.run_advisor(PERSONAS[0], summary, demo.SAMPLE_INTERESTS)
    assert "Could not read" not in result["goal"]
    assert len(result["steps"]) >= 3


def test_one_roadmap_for_a_goal():
    extracted = skills.extract_skills(demo.SAMPLE_RESUME)
    result = advisors.build_roadmap(PERSONAS[3], extracted, "Data Analyst", demo.SAMPLE_INTERESTS)
    assert len(result["steps"]) >= 3


def test_gap_analysis():
    extracted = skills.extract_skills(demo.SAMPLE_RESUME)
    text = advisors.analyze_gap(extracted, "Machine Learning Engineer")
    assert len(text) > 100
