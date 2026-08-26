import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_ORG = os.getenv("GITHUB_ORG")

if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN is not configured.")

if not GITHUB_ORG:
    raise ValueError("GITHUB_ORG is not configured.")