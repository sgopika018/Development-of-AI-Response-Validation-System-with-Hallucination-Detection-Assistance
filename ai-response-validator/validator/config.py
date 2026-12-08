import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # dotenv is optional
    pass

NLI_MODEL = os.getenv("NLI_MODEL", "facebook/bart-large-mnli")
ENTAIL_T = float(os.getenv("ENTAIL_THRESHOLD", "0.70"))
CONTRA_T = float(os.getenv("CONTRADICT_THRESHOLD", "0.70"))
MARGIN = float(os.getenv("DECISION_MARGIN", "0.20"))
WIKI_PAGES = int(os.getenv("WIKI_PAGES", "3"))
TOP_PASSAGES = int(os.getenv("TOP_PASSAGES", "3"))
MAX_ANSWER_CHARS = 8000
DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "history.db"))
