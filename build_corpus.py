"""Step 1 of the pipeline: collect documents into data/docs.jsonl.

Sources it reads:
  1. data/raw/<category>/*.txt  -- hand-collected articles (schemes, crop guides).
     First line = title, rest = body. Folder name = category ("schemes", "crops", ...).
  2. data/raw/kcc.csv (optional) -- Kisan Call Centre query/answer dataset from
     data.gov.in. Each Q&A pair becomes one document. This alone gets you
     well past 1,000 documents.

Run:  python build_corpus.py
"""
import glob
import json
import os

import pandas as pd

from language import detect_language

RAW = "data/raw"
OUT = "data/docs.jsonl"
MAX_KCC_ROWS = 5000

# KCC column names differ slightly between yearly files -- first match wins
Q_COLS = ["QueryText", "query_text", "Query"]
A_COLS = ["KccAns", "kccans", "Answer"]
CROP_COLS = ["Crop", "crop"]
STATE_COLS = ["StateName", "state_name", "State"]


def pick(df, candidates):
    return next((c for c in candidates if c in df.columns), None)


def text_docs():
    for path in glob.glob(os.path.join(RAW, "*", "*.txt")):
        category = os.path.basename(os.path.dirname(path))
        lines = open(path, encoding="utf-8").read().strip().split("\n", 1)
        title, body = lines[0].strip(), (lines[1] if len(lines) > 1 else "").strip()
        yield {"title": title, "text": body, "category": category,
               "lang": detect_language(title + body), "source": os.path.basename(path)}


def kcc_docs():
    path = os.path.join(RAW, "kcc.csv")
    if not os.path.exists(path):
        print("No data/raw/kcc.csv found -- skipping KCC data.")
        return
    df = pd.read_csv(path, low_memory=False)
    q, a = pick(df, Q_COLS), pick(df, A_COLS)
    crop, state = pick(df, CROP_COLS), pick(df, STATE_COLS)
    df = df.dropna(subset=[q, a]).drop_duplicates(subset=[q]).head(MAX_KCC_ROWS)
    for _, row in df.iterrows():
        qt, at = str(row[q]).strip(), str(row[a]).strip()
        if len(at) < 15:  # drop junk answers like "ok" / "call later"
            continue
        meta = " | ".join(str(row[c]) for c in (crop, state) if c and pd.notna(row[c]))
        yield {"title": qt[:120], "text": f"Question: {qt}\nAnswer: {at}\n({meta})",
               "category": "crops", "lang": detect_language(qt + at), "source": "KCC"}


def main():
    os.makedirs("data", exist_ok=True)
    n = 0
    with open(OUT, "w", encoding="utf-8") as f:
        for gen in (text_docs(), kcc_docs()):
            for doc in gen:
                doc["id"] = f"doc{n:05d}"
                f.write(json.dumps(doc, ensure_ascii=False) + "\n")
                n += 1
    print(f"Wrote {n} documents to {OUT}")


if __name__ == "__main__":
    main()
