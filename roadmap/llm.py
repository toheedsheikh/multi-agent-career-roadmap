import random
import time

from . import config, demo


def retry_with_backoff(fn, attempts=4, base_delay=1.0):
    last = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:  # rate limits and flaky responses, mostly
            if type(e).__name__ in ("AuthenticationError", "NotFoundError", "BadRequestError"):
                raise  # a wrong key or model name will not fix itself
            last = e
            time.sleep(base_delay * (2 ** i) + random.random() * 0.5)
    raise last


def run_task(key, role, goal, backstory, description, expected_output):
    """One agent, one task, returns the raw text.

    `key` only matters in demo mode, where it picks the prewritten answer.
    """
    if config.DEMO:
        return demo.canned(key)

    # crewai is slow to import, so only do it when we actually call the model
    from crewai import Agent, Crew, Task
    from crewai.llm import LLM

    def call():
        llm = LLM(model=config.MODEL, api_key=config.GOOGLE_API_KEY)
        agent = Agent(role=role, goal=goal, backstory=backstory, llm=llm)
        task = Task(description=description, expected_output=expected_output, agent=agent)
        return Crew(agents=[agent], tasks=[task]).kickoff().raw

    return retry_with_backoff(call)
