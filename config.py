from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.environ["ANTHROPIC_API_KEY"]
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

# Illustrative pricing (USD per 1M tokens) - check the current pricing page
PRICE_PER_1M_INPUT_TOKENS = 3.0
PRICE_PER_1M_OUTPUT_TOKENS = 15.0