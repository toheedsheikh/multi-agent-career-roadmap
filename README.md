# Career Roadmap Strategist

My final year major project. You give it a resume and it plans a career path, but instead of one answer it asks four "advisors" that care about different things:

- **Analyst**: reuse what you already know, upskill as little as possible
- **Passion Coach**: follow what you are interested in
- **Strategist**: pick something that will still be in demand
- **Accelerator**: get to a first job as fast as possible

Each advisor is a CrewAI agent with its own goal and backstory, running on Gemini. The app has three tools:

- **Discover careers** (divergent thinking): you give a resume and your interests, and every advisor decides on their own which career suits you, explains why, and draws the path to it. Four advisors, four goals, four paths.
- **Plan toward a goal** (convergent thinking): the same inputs plus a target goal. Now all four advisors plan for that one goal. Their paths are different, but they all end at the same place.
- **Gap analysis**: one agent compares your skills with a role and lists what is missing, by priority.

Roadmaps are shown as a step list and as a flow chart (hover a box for the detail).

![discover careers](docs/discover.png)

![plan toward a goal](docs/plan.png)

## Running it

Python 3.10+ (I used 3.11).

```bash
git clone <this repo>
cd multi-agent-career-roadmap
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

With no API key the app starts in **demo mode** and shows prewritten sample output, so you can click around without setting anything up. The "Fill with a sample resume" button gives it something to work with. None of the demo text comes from the model.

For real results get a Gemini key from Google AI Studio and put it in a `.env` file (see `.env.example`):

```
GOOGLE_API_KEY=your-key
```

It uses `gemini-3.5-flash-lite` by default. I first built it on `gemini-2.5-flash-lite`, which new keys can no longer use. Any model name litellm understands can go in `DEFAULT_MODEL`.

Tests:

```bash
pip install -r requirements-dev.txt
pytest
```

Most of them run offline. `tests/test_demo_flow.py` uses the demo answers. `tests/test_live_path_stubbed.py` runs the real code path (crewai, the prompts, the parsing, the Streamlit pages) with the network call to the model replaced by a fake answer. `tests/test_live.py` calls Gemini for real and is skipped unless `GOOGLE_API_KEY` is set. The fake-model tests show the wiring works, but only the live ones show that real Gemini answers parse.

## How it is put together

```
app.py            Streamlit entry point and sidebar
views/            one file per page, plus shared widgets
roadmap/
  personas.py     the four advisors
  advisors.py     the prompts for advisors, roadmaps and the gap analysis
  skills.py       resume -> skill list / short summary
  llm.py          runs one CrewAI agent + task, with retries
  parsing.py      turns the model's text into steps
  graph.py        pyvis flow chart
  demo.py         sample resume and the prewritten demo answers
tests/
```

Each call is one agent with one task. Discover and Plan make four calls plus one for the resume, so a live run takes a little while.

## Limitations

- The roadmaps are only as good as what the model says. Nothing checks them against real job data, so treat them as a starting point.
- The advisors never talk to each other. In both modes each one makes its own call, so the four answers are independent.
- Steps are read out of the model's text with simple rules (numbered lines). If the model ignores the requested format, the page falls back to showing the raw answer.
- The four calls run one after another. On the free Gemini tier you can hit rate limits, in which case it retries a few times and then shows an error.
- PDF reading uses PyPDF2, so scanned resumes without a text layer will not work. Paste the text instead.

## Background

This grew out of a review paper I co-authored, published in 2025: *Simulating Multi-Agent Reasoning for Diverse and Adaptive Career Strategies: A Review*, in a Springer volume ([book page](https://link.springer.com/book/10.1007/978-3-032-12834-8)). The paper surveys multi-agent reasoning, knowledge graphs and simulation for career planning. This app is a small working version of its divergent and convergent thinking idea, not an implementation of everything the paper discusses.

## History

The first versions (Sep 2025) were a networkx/pyvis prototype and separate Streamlit scripts for each tool. The multi-agent version came later, and this repo is the cleaned up result with all three tools in one app.
