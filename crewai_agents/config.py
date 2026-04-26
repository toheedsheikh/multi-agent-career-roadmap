import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

# Centralized API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "REMOVED")

# Optional: Centralize default models here for easy updates in the future
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gemini/gemini-2.5-flash-lite")
