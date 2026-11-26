import os

os.environ["DEMO_MODE"] = "1"

import pytest

from roadmap import advisors, demo, resume, skills
from roadmap.graph import roadmap_html
from roadmap.personas import PERSONAS


def test_advisors_in_demo_mode():
    summary = skills.summarize_resume(demo.SAMPLE_RESUME)
    results = advisors.run_all_advisors(summary, demo.SAMPLE_INTERESTS)
    assert [r["persona"] for r in results] == [p["name"] for p in PERSONAS]
    for r in results:
        assert r["goal"] and len(r["steps"]) >= 5


def test_roadmaps_in_demo_mode():
    extracted = skills.extract_skills(demo.SAMPLE_RESUME)
    results = advisors.build_all_roadmaps(extracted, "Machine Learning Engineer")
    assert len(results) == 4
    assert all(len(r["steps"]) == 5 for r in results)


def test_gap_in_demo_mode():
    assert "Missing skills" in advisors.analyze_gap("Python", "ML Engineer")


def test_short_resume_rejected():
    with pytest.raises(ValueError):
        resume.check_resume_text("too short")


def test_graph_contains_every_step():
    steps = [{"title": "Learn SQL", "detail": "joins"}, {"title": "Ship it", "detail": ""}]
    html = roadmap_html(steps)
    assert "Learn SQL" in html and "Ship it" in html and "<html" in html
