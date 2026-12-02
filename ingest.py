"""Step 2 of the pipeline: chunk documents -> embed -> build FAISS index.

Run after build_corpus.py:  python ingest.py
"""
import json
import os

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from config import CHUNK_OVERLAP, CHUNK_SIZE, DOCS_FILE, EMBED_MODEL, INDEX_DIR


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    if len(text) <= size:
        return [text]
    chunks, start = [], 0
    while start < len(text):
        end = start + size
        # try to break on a sentence boundary
        cut = text.rfind(". ", start, end)
        if cut > start + size // 2:
            end = cut + 1
        chunks.append(text[start:end].strip())
        start = end - overlap
    return [c for c in chunks if c]


def main():
    docs = [json.loads(line) for line in open(DOCS_FILE, encoding="utf-8")]
    meta, texts = [], []
    for d in docs:
        for j, ch in enumerate(chunk_text(d["text"])):
            texts.append(f"{d['title']}\n{ch}")
            meta.append({"doc_id": d["id"], "chunk": j, "title": d["title"], "text": ch,
                         "category": d["category"], "lang": d.get("lang", "en"),
                         "source": d.get("source", "")})
    print(f"{len(docs)} documents -> {len(texts)} chunks. Embedding...")

    model = SentenceTransformer(EMBED_MODEL)
    emb = model.encode(texts, batch_size=64, show_progress_bar=True,
                       normalize_embeddings=True).astype("float32")

    index = faiss.IndexFlatIP(emb.shape[1])  # inner product on normalized vectors = cosine
    index.add(emb)

    os.makedirs(INDEX_DIR, exist_ok=True)
    faiss.write_index(index, os.path.join(INDEX_DIR, "agri.faiss"))
    with open(os.path.join(INDEX_DIR, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)
    print(f"Index saved to {INDEX_DIR}/ ({index.ntotal} vectors, dim={emb.shape[1]})")


if __name__ == "__main__":
    main()
