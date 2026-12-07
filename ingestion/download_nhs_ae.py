"""Download the NHS England monthly A&E CSV to data/raw/."""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv

from nhs_ae import FILE_PATH


def download(url, path):
    """Save the file at url to path, after checking that it looks like the A&E CSV."""
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    header = response.text.split("\n", 1)[0]
    if "Org Code" not in header:
        raise ValueError("The downloaded file is not the NHS A&E CSV")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(response.content)
    return len(response.content)


def main():
    """Download the file at the address in NHS_AE_URL."""
    load_dotenv()
    size = download(os.environ["NHS_AE_URL"], FILE_PATH)
    print(f"Saved {size:,} bytes to {FILE_PATH}")


if __name__ == "__main__":
    main()
