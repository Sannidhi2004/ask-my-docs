import os
import sys
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"


def download(source, user_agent):
    path = RAW_DIR / source["file"]
    if path.exists():
        print(f"skip   {path.name} (already downloaded)")
        return

    response = requests.get(source["url"], headers={"User-Agent": user_agent}, timeout=60)
    response.raise_for_status()

    path.write_text(response.text, encoding="utf-8")
    print(f"saved  {path.name} ({len(response.text):,} characters)")


def main():
    user_agent = os.environ.get("SEC_USER_AGENT")
    if not user_agent:
        sys.exit('Set SEC_USER_AGENT first, e.g. export SEC_USER_AGENT="Your Name you@example.com"')

    sources = yaml.safe_load((ROOT / "sources.yaml").read_text())
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for source in sources:
        download(source, user_agent)


if __name__ == "__main__":
    main()
