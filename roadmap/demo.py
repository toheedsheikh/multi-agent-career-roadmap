"""Prewritten sample output, shown when there is no API key.

None of this comes from the model. It only exists so the app can be tried
(and tested) without a Gemini key.
"""

SAMPLE_RESUME = """Sample Candidate
Final-year B.Tech, Computer Science

Skills: Python, SQL, pandas, NumPy, scikit-learn, Flask, Git, basic HTML/CSS
Projects:
- Sales dashboard: cleaned a 200k-row CSV with pandas, built charts and a small Flask app to browse them.
- Movie recommender: content-based recommender with TF-IDF and cosine similarity.
- Attendance tracker: Flask + SQLite app used by a college club.
Internship: 2 months as a data entry and reporting intern, automated a weekly Excel report with Python.
Strengths: learns quickly, writes things down, comfortable presenting to small groups.
"""

SAMPLE_ROLE = "Machine Learning Engineer"  # the prewritten roadmaps below are written for this role
SAMPLE_INTERESTS = "Working with data, building small tools people actually use, a bit of machine learning."

_ADVISORS = {
    "Analyst": """CAREER_GOAL: Data Analyst
REASON: SQL, pandas and the dashboard project already cover most of what the role asks for.
ROADMAP:
1. Tighten SQL : practice joins, window functions and CTEs on a real dataset
2. Pick up a BI tool : rebuild the sales dashboard in Power BI or Metabase
3. Statistics refresher : hypothesis tests, confidence intervals, A/B test basics
4. Write two case studies : problem, data, method, what changed because of it
5. Apply for analyst roles : tailor the resume around the dashboard and the weekly report automation
""",
    "Passion Coach": """CAREER_GOAL: Machine Learning Engineer
REASON: The interest in building tools plus the recommender project points to ML that ships, not just notebooks.
ROADMAP:
1. Finish a structured ML course : cover supervised learning and evaluation properly
2. Turn the recommender into an API : serve it with FastAPI and add a simple front end
3. Learn one deep learning framework : PyTorch, with a small image or text project
4. Enter a Kaggle competition : learn from other people's notebooks
5. Write up the projects : a short README and a demo for each
6. Contribute to an open source ML library : start with docs or small fixes
""",
    "Strategist": """CAREER_GOAL: MLOps Engineer
REASON: Demand is growing for people who can deploy and monitor models, and few beginners prepare for it.
ROADMAP:
1. Get comfortable with Docker : containerize the Flask and recommender apps
2. Learn Git workflows and CI : run tests on every push with GitHub Actions
3. Cloud basics : deploy one service on AWS or GCP
4. Experiment tracking : MLflow or Weights & Biases on the recommender
5. Monitoring : log predictions and watch for drift on a toy example
""",
    "Accelerator": """CAREER_GOAL: Python Backend Developer
REASON: Flask, SQL and Git are enough to start applying quickly while ML skills grow on the side.
ROADMAP:
1. Learn FastAPI : rebuild the attendance tracker with it in a week
2. Learn Postgres and migrations : replace SQLite
3. Add authentication and tests : pytest and JWT
4. Deploy it : Render or a small VPS
5. Apply to 10 junior backend roles : keep the demo link at the top of the resume
""",
}

_ROADMAPS = {
    "Analyst": """1. Audit what you already have : list the ML and data skills from the resume that map to the role
2. Fill the biggest gap first : model evaluation and feature engineering
3. Rework the recommender : add proper train/test splits and metrics
4. Package it : a clean repo, a README and a short demo
5. Apply : target roles that list scikit-learn and SQL
""",
    "Passion Coach": """1. Pick a problem you care about : music, sports or study tools all work
2. Build a small end-to-end model on it : data collection to a simple web page
3. Share it : post the write-up and ask for feedback
4. Go deeper on one part you enjoyed : for example ranking or NLP
5. Turn it into a portfolio piece : record a two minute demo
""",
    "Strategist": """1. Read ten recent job posts : note the tools that repeat
2. Learn the deployment side : Docker and a cloud basic
3. Add monitoring to one project : logs and a simple dashboard
4. Specialise : pick recommendation systems or time series
5. Build a network : talk to two people doing the job
""",
    "Accelerator": """1. Week 1-2 : Python and pandas sprint on real datasets
2. Week 3-4 : scikit-learn pipelines and one Kaggle submission
3. Week 5 : deploy the model behind an API
4. Week 6 : polish the resume and portfolio
5. Week 7 onward : apply daily and keep a log of interviews
""",
}

_GAP = """### Matching skills
- Python, pandas, NumPy
- scikit-learn (recommender project)
- SQL and Git
- Flask for simple services

### Missing skills
| Skill | Priority | Suggestion |
| --- | --- | --- |
| Model evaluation and tuning | High | Cross-validation, precision/recall, hyperparameter search on a Kaggle dataset |
| Deep learning basics | High | A PyTorch tutorial series, then one small project |
| Deployment (Docker, cloud) | Medium | Containerize the Flask app and deploy it once |
| Experiment tracking | Low | Try MLflow on an existing project |

### Readiness
A reasonable base for an entry-level role. The main work is showing that you can evaluate and ship a model, not just train one.
"""

_SKILLS = """- Python, SQL, pandas, NumPy, scikit-learn
- Flask, Git, basic HTML/CSS
- Data cleaning and reporting automation
- Communication and presenting to small groups
- Self-directed learning
"""

_SUMMARY = """- Solid Python and SQL base with pandas and scikit-learn project experience
- Has built and shipped small Flask tools used by real people
- Learns quickly and communicates clearly
"""


def canned(key: str) -> str:
    if key == "skills":
        return _SKILLS
    if key == "summary":
        return _SUMMARY
    if key == "gap":
        return _GAP
    kind, _, persona = key.partition(":")
    return {"advisor": _ADVISORS, "roadmap": _ROADMAPS}[kind][persona]
