import os

from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL = os.getenv("DEFAULT_MODEL", "gemini/gemini-2.5-flash-lite")

# With no key (or DEMO_MODE=1) the app shows prewritten sample output instead of calling Gemini.
DEMO = os.getenv("DEMO_MODE", "").lower() in ("1", "true", "yes") or not GOOGLE_API_KEY
