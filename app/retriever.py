from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data" / "docs"
_WORD = re.compile(r"[a-z0-9]+")


@dataclass
class Chunk:
    id: str
    source: str
    text: str


class Retriever:
    def __init__(self, docs_dir: Path = DATA_DIR, chunk_size: int = 500, overlap: int = 80):
        self.chunks: list[Chunk] = []
        self._tok: list[list[str]] = []
        self._df: dict[str, int] = {}
        self._n = 0
        for p in sorted(docs_dir.glob("*.md")):
            text = re.sub(r"\s+", " ", p.read_text(encoding="utf-8")).strip()
            i, n = 0, len(text)
            j = 0
            while i < n:
                self.chunks.append(Chunk(id=f"{p.stem}:{j}", source=p.name, text=text[i : i + chunk_size]))
                j += 1
                if i + chunk_size >= n:
                    break
                i += chunk_size - overlap
        self._tok = [self._tokens(c.text) for c in self.chunks]
        self._n = len(self._tok)
        for toks in self._tok:
            for t in set(toks):
                self._df[t] = self._df.get(t, 0) + 1

    @staticmethod
    def _tokens(text: str) -> list[str]:
        return _WORD.findall(text.lower())

    def search(self, query: str, k: int = 4) -> list[dict]:
        q = self._tokens(query)
        if not q or not self.chunks:
            return []
        avgdl = sum(len(t) for t in self._tok) / max(self._n, 1)
        k1, b = 1.5, 0.75
        scored: list[tuple[float, int]] = []
        for i, toks in enumerate(self._tok):
            dl, s = len(toks), 0.0
            for term in q:
                tf = toks.count(term)
                if not tf:
                    continue
                idf = math.log(1 + (self._n - self._df.get(term, 0) + 0.5) / (self._df.get(term, 0) + 0.5))
                s += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avgdl))
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [
            {"id": self.chunks[i].id, "source": self.chunks[i].source, "score": round(s, 3), "text": self.chunks[i].text}
            for s, i in scored[:k]
        ]


retriever = Retriever()
