import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_llm_client() -> OpenAI:
    """Return an OpenAI-compatible client configured for the LLM proxy."""
    base_url = os.environ["LLM_PROXY_BASE_URL"]
    api_key = os.environ["LLM_PROXY_API_KEY"]
    return OpenAI(base_url=base_url, api_key=api_key)
