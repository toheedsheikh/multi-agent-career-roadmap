# Career Roadmap Strategist

My final year major project. You give it a resume and it plans a career path, but instead of one answer it asks four "advisors" that care about different things:

- **Analyst**: reuse what you already know, upskill as little as possible
- **Passion Coach**: follow what you are interested in
- **Strategist**: pick something that will still be in demand
- **Accelerator**: get to a first job as fast as possible

Each advisor is a CrewAI agent with its own goal and backstory, running on Gemini. The app has three tools:

- **Discover careers**: you only give a resume and your interests. Every advisor picks a different career, explains why, and lays out the steps.
- **Plan a roadmap**: you already know the role. Every advisor writes a roadmap to it in their own style.
- **Gap analysis**: one agent compares your skills with a role and lists what is missing, by priority.

Roadmaps are shown as a step list and as a flow chart (hover a box for the detail).

![discover careers](docs/discover.png)

![plan a roadmap](docs/plan.png)

## Running it

Python 3.10+ (I used 3.11).

```bash
git clone <this repo>
cd career-roadmap-strategist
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

Tests (they run offline in demo mode):

```bash
pip install -r requirements-dev.txt
pytest
```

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
- The "convergent" page gives one roadmap per advisor for the role you chose. It does not merge them into a single combined plan. That was part of the original idea and I have not built it.
- Steps are read out of the model's text with simple rules (numbered lines). If the model ignores the requested format, the page falls back to showing the raw answer.
- The four calls run one after another. On the free Gemini tier you can hit rate limits, in which case it retries a few times and then shows an error.
- PDF reading uses PyPDF2, so scanned resumes without a text layer will not work. Paste the text instead.

## History

The first versions (Sep 2025) were a networkx/pyvis prototype and separate Streamlit scripts for each tool. The multi-agent version came later, and this repo is the cleaned up result with all three tools in one app.
