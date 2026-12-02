from roadmap.parsing import parse_advisor_output, parse_roadmap, split_title


def test_split_title():
    assert split_title("Learn SQL: joins and CTEs") == ("Learn SQL", "joins and CTEs")
    assert split_title("Just a title") == ("Just a title", "")


def test_advisor_output_plain():
    raw = "CAREER_GOAL: Data Analyst\nREASON: fits\nROADMAP:\n1. Learn SQL : joins\n2. Build a dashboard : in Metabase\n"
    out = parse_advisor_output(raw)
    assert out["goal"] == "Data Analyst"
    assert out["reason"] == "fits"
    assert [s["title"] for s in out["steps"]] == ["Learn SQL", "Build a dashboard"]
    assert out["steps"][0]["detail"] == "joins"


def test_advisor_output_with_markdown():
    raw = "**CAREER_GOAL:** ML Engineer\n**REASON:** likes building\n**ROADMAP:**\n1. **Learn PyTorch**: basics\n"
    out = parse_advisor_output(raw)
    assert out["goal"] == "ML Engineer"
    assert out["steps"][0]["title"] == "Learn PyTorch"


def test_advisor_output_garbage():
    out = parse_advisor_output("sorry, I cannot help")
    assert out["steps"] == []
    assert "Could not read" in out["goal"]


def test_roadmap_numbered_with_detail_lines():
    text = "1. Learn Docker\n   - containerize the app\n   - push to a registry\n2. Deploy: put it on a small VPS\n"
    steps = parse_roadmap(text)
    assert len(steps) == 2
    assert steps[0]["title"] == "Learn Docker"
    assert "containerize the app" in steps[0]["detail"]
    assert steps[1] == {"title": "Deploy", "detail": "put it on a small VPS"}


def test_roadmap_milestone_style():
    steps = parse_roadmap("Milestone: Learn Git\nbasics first\nMilestone: Ship a project\n")
    assert [s["title"] for s in steps] == ["Learn Git", "Ship a project"]


def test_roadmap_fallback_when_nothing_matches():
    steps = parse_roadmap("Just read a lot and build things.")
    assert steps == [{"title": "Roadmap", "detail": "Just read a lot and build things."}]



def test_advisor_labels_written_loosely():
    raw = "Career Goal: Data Analyst\nReasoning - fast way in\nRoadmap\n1. Learn SQL: joins\n2. Build a dashboard"
    out = parse_advisor_output(raw)
    assert out["goal"] == "Data Analyst"
    assert out["reason"] == "fast way in"
    assert [s["title"] for s in out["steps"]] == ["Learn SQL", "Build a dashboard"]


def test_advisor_goal_on_next_line_and_preamble():
    raw = "As the Accelerator, I think the goal should be quick.\nCAREER_GOAL:\nData Analyst\nREASON: quick\nROADMAP:\n1. Excel"
    out = parse_advisor_output(raw)
    assert out["goal"] == "Data Analyst"
    assert len(out["steps"]) == 1


def test_long_step_title_still_split():
    title, detail = split_title("Study cloud data platforms (AWS, Azure, GCP - e.g., S3, Redshift, BigQuery, Glue) : Cloud skills matter")
    assert title.startswith("Study cloud data platforms")
    assert detail == "Cloud skills matter"
