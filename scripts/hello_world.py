import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils_llm import get_llm_client  # noqa: E402


def main() -> None:
    client = get_llm_client()
    response = client.chat.completions.create(
        model=os.environ.get("LLM_PROXY_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": "Say hello world!"}],
    )
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
