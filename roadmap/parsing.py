import re

_NUMBERED = re.compile(r"^\s*(\d+)[.)]\s+(.*)$")
_MILESTONE = re.compile(r"^\s*milestone\s*\d*\s*[:\-]\s*(.*)$", re.I)


def _strip_md(line: str) -> str:
    return re.sub(r"[*#`]", "", line).strip()


def split_title(text: str, max_title=80):
    """'Learn SQL: joins and window functions' -> ('Learn SQL', 'joins and window functions')"""
    head, sep, tail = text.partition(":")
    if sep and 0 < len(head.strip()) <= max_title:
        return head.strip(), tail.strip()
    return text.strip(), ""


def parse_advisor_output(raw: str) -> dict:
    """Parse the CAREER_GOAL / REASON / ROADMAP block an advisor returns."""
    goal, reason, steps = "", "", []
    in_roadmap = False
    for line in raw.splitlines():
        clean = _strip_md(line)
        if not clean:
            continue
        upper = clean.upper()
        if upper.startswith("CAREER_GOAL"):
            goal = clean.split(":", 1)[-1].strip()
        elif upper.startswith("REASON"):
            reason = clean.split(":", 1)[-1].strip()
        elif upper.startswith("ROADMAP"):
            in_roadmap = True
        elif in_roadmap:
            m = _NUMBERED.match(clean)
            if m:
                title, why = split_title(m.group(2))
                steps.append({"title": title, "detail": why})
    return {"goal": goal or "Could not read a goal from the answer", "reason": reason, "steps": steps}


def parse_roadmap(text: str) -> list:
    """Free-form roadmap text -> [{'title', 'detail'}]. Lines under a step become its detail."""
    steps, current, extra = [], None, []

    def flush():
        if current is not None:
            title, detail = split_title(current)
            body = " ".join([detail] + extra).strip()
            steps.append({"title": title, "detail": body})

    for line in text.splitlines():
        clean = _strip_md(line)
        if not clean:
            continue
        m = _MILESTONE.match(clean) or _NUMBERED.match(clean)
        if m:
            flush()
            current = m.group(m.lastindex)
            extra = []
        elif current is not None:
            extra.append(clean.lstrip("-• ").strip())
    flush()

    if not steps and text.strip():
        steps.append({"title": "Roadmap", "detail": text.strip()})
    return steps

