
import csv
import io
import urllib.request
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

URL = "https://mlg.ucd.ie/files/datasets/bbc-fulltext.zip"
ZIP_PATH = DATA_DIR / "bbc-fulltext.zip"
OUTPUT_PATH = DATA_DIR / "bbc_raw.csv"

DATA_DIR.mkdir(exist_ok=True)

print("Downloading BBC News dataset...")

request = urllib.request.Request(
    URL,
    headers={"User-Agent": "BBC-News-Search-Engine"}
)

with urllib.request.urlopen(request, timeout=60) as response:
    ZIP_PATH.write_bytes(response.read())

print("Download completed.")

rows = []

with zipfile.ZipFile(ZIP_PATH, "r") as archive:
    for name in archive.namelist():
        path = Path(name)

        if path.suffix.lower() != ".txt":
            continue

        parts = path.parts

        if len(parts) < 3:
            continue

        category = parts[-2].lower()

        if category not in {
            "business", "entertainment", "politics",
            "sport", "tech"
        }:
            continue

        content = archive.read(name).decode(
            "latin-1", errors="replace"
        ).strip()

        lines = content.splitlines()
        title = lines[0].strip() if lines else ""
        article_text = "\n".join(lines[1:]).strip()

        rows.append({
            "title": title,
            "category": category,
            "text": article_text
        })

with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["title", "category", "text"]
    )
    writer.writeheader()
    writer.writerows(rows)

print("Total articles:", len(rows))
print("Raw dataset saved:", OUTPUT_PATH)
