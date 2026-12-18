
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "bbc_processed.csv"
INDEX_DIR = BASE_DIR / "index"

df = pd.read_csv(DATA_FILE)

inverted_index = defaultdict(list)

for doc_id, text in enumerate(df["processed_text"].fillna("")):
    unique_terms = set(text.split())

    for term in unique_terms:
        inverted_index[term].append(doc_id)

inverted_index = {
    term: sorted(doc_ids)
    for term, doc_ids in sorted(inverted_index.items())
}

df_frequency = {
    term: len(doc_ids)
    for term, doc_ids in inverted_index.items()
}

INDEX_DIR.mkdir(exist_ok=True)

with open(INDEX_DIR / "rebuilt_inverted_index.json", "w") as f:
    json.dump(inverted_index, f)

with open(INDEX_DIR / "rebuilt_df_frequency.json", "w") as f:
    json.dump(df_frequency, f)

print("Index rebuilt successfully!")
print("Documents:", len(df))
print("Unique terms:", len(inverted_index))
print("DF terms:", len(df_frequency))
print("Postings sorted:", all(
    ids == sorted(ids) for ids in inverted_index.values()
))
print("Files saved in index/ as rebuilt files.")
