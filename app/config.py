
import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load environment variables
load_dotenv(
    dotenv_path=PROJECT_ROOT / ".env",
    override=True
)

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

# Gmail escalation configuration
ESCALATION_EMAIL_TO = os.getenv(
    "ESCALATION_EMAIL_TO", ""
).strip()

GMAIL_CREDENTIALS_FILE = PROJECT_ROOT / "credentials.json"
GMAIL_TOKEN_FILE = PROJECT_ROOT / "token.json"

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]


def validate_config():
    """Validate required application configuration."""

    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing. Check your project .env file."
        )

    if not OPENAI_MODEL:
        raise ValueError("OPENAI_MODEL is missing.")

    return True
