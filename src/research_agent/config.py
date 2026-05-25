import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str = os.environ["ANTHROPIC_API_KEY"]
MODEL: str = os.environ.get("MODEL", "claude-sonnet-4-6")
MAX_STEPS: int = int(os.environ.get("MAX_STEPS", "10"))
