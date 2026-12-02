"""FAISS retriever over the agriculture knowledge base."""
import json
import os

import faiss
from sentence_transformers import SentenceTransformer

from config import EMBED_MODEL, INDEX_DIR, TOP_K


class Retriever:
    def __init__(self):
        self.index = faiss.read_index(os.path.join(INDEX_DIR, "agri.faiss"))
        with open(os.path.join(INDEX_DIR, "meta.json"), encoding="utf-8") as f:
            self.meta = json.load(f)
        self.model = SentenceTransformer(EMBED_MODEL)

    def search(self, query: str, k: int = TOP_K, category: str | None = None) -> list[dict]:
        q = self.model.encode([query], normalize_embeddings=True).astype("float32")
        # over-fetch so we still have k results after category filtering
        scores, ids = self.index.search(q, k * 5 if category else k)
        hits = []
        for score, i in zip(scores[0], ids[0]):
            if i < 0:
                continue
            m = self.meta[i]
            if category and m["category"] != category:
                continue
            hits.append({**m, "score": float(score)})
            if len(hits) == k:
                break
        return hits
