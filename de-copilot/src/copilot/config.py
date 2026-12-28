import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://copilot_ro:copilot_ro_dev@localhost:5433/retail")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
