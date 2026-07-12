import os

from dotenv import load_dotenv
from huggingface_hub import snapshot_download

load_dotenv()


def main() -> None:
    local_dir = os.path.join(os.environ["LOCALSSD"], "data", "gsm8k", "v1")
    path = snapshot_download(
        repo_id="openai/gsm8k",
        repo_type="dataset",
        local_dir=local_dir,
    )
    print(f"Downloaded openai/gsm8k to {path}")


if __name__ == "__main__":
    main()
