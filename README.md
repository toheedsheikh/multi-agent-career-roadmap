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

## Why I built it

Career guidance tools mostly do one thing: match the words in your resume to the words in job postings and hand you a ranked list. The research side is not far off. Systems built on temporal knowledge graphs (CAPER, TimeTraveler, RE-GCN) are good at predicting the single most likely next role, but they still give one path, not a set of options to compare. They also rarely say why they recommended something, and they treat everyone the same no matter how much risk they are willing to take or how they like to learn.

This project started from a review paper I wrote with my co-authors, where we compared these systems feature by feature. The gap we kept finding was that almost nothing combines two kinds of thinking:

- **Divergent thinking**: from one skill set, explore several *different* career goals.
- **Convergent thinking**: for one fixed goal, produce several *different* strategies to reach it.

None of the systems we compared did both with agents that reason from different personalities and show their reasoning. Multi-agent LLM frameworks like CAMEL and MetaGPT show that giving agents different roles helps, but they are built for things like software engineering, not careers. The closest career work (a multi-path "what-if" simulation framework) visualises scenarios but has no persona-diverse agents and little explanation.

The app is a working version of that core idea:

| In the paper | In this app |
|---|---|
| Persona-driven agents, each with its own reasoning bias | Four CrewAI advisors: Analyst (reuse skills), Passion Coach (interests), Strategist (demand), Accelerator (speed) |
| Divergent exploration | **Discover careers**: each advisor picks its own goal for you |
| Convergent planning | **Plan toward a goal**: all four plan for the same goal, by different routes |
| Explainable output | Every goal comes with the advisor's reason, and every step with why it is there |
| Visual roadmaps to compare paths | Step lists and a flow chart per advisor, side by side |

What the paper proposes but this app does **not** do yet: grounding paths in live job-market data, mapping skills to a standard ontology (O*NET or ESCO), scoring paths by market fit, effort, risk and time, simulating them under uncertainty, and learning from user feedback over time. Those are the next steps.

## Beyond careers

The paper ends by pointing out that nothing about this setup is specific to careers. You give it where you are now, optionally where you want to end up, and a few agents that think differently, and it maps out several paths and explains each one. That fits any decision where you want to compare options rather than get one answer. Some examples of what the personas could look like:

| Domain | Divergent question | Convergent question | Possible personas |
|---|---|---|---|
| Business | What new products could we build with our current team? | How do we reach 10k customers this year? | Cost-cutter, growth-first, risk-averse, customer-first |
| Finance | Where could these savings go? | How do I build a 1 year emergency fund? | Conservative, aggressive, tax-focused, liquidity-first |
| Healthcare | What care options exist for this condition? | How does this patient get back to walking unaided? | Evidence-first, low-cost, fastest recovery, least invasive |
| Education | What could a student with these strengths study next? | How does this class reach a pass in maths by March? | Fundamentals-first, project-based, exam-focused, interest-led |
| Policy making | What could the city do about traffic? | How do we cut commute times by 20%? | Budget, equity, environmental, quick-win |

The paper also mentions two less obvious uses: modelling how a specific person tends to decide (agents tuned to their way of thinking, to study the psychology of their choices), and agents built from the biographies of well-known people, so you can ask how they might have approached your decision.

These are directions, not things the code does. Pointing it at another domain would mostly mean writing new personas and prompts, since the agent, parsing and roadmap code is not career-specific.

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

## Paper

Moh Toheed, Anshika Singh, Rashmi Rathi Upadhyay, Kanika Singla. *Simulating Multi-agent Reasoning for Diverse and Adaptive Career Strategies: A Review*. In: Security and Privacy (ICSP 2025), Communications in Computer and Information Science, vol. 2799, Springer, 2025. https://doi.org/10.1007/978-3-032-12834-8_8

The paper is a review plus a proposed framework. This repo is my prototype of its central idea, built as my final year project.
