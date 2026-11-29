import re
from functools import lru_cache
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
from src.config import EMBEDDING_MODEL, KNOWLEDGE_BASE_PATH, TOP_K


def load_articles(path=KNOWLEDGE_BASE_PATH):
    text = Path(path).read_text(encoding="utf-8")
    sections = re.split(r"(?m)^##\\s+", text)
    articles = []
    for section in sections:
        lines = section.strip().splitlines()
        if not lines:
            continue
        title = lines[0].strip().lstrip("#").strip()
        body = "\n".join(lines[1:]).strip()
        if body and title.lower() != "demo customer support knowledge base":
            articles.append({"title": title, "content": body})
    if not articles:
        raise ValueError("No articles found. Add Markdown sections beginning with ##.")
    return articles


@lru_cache(maxsize=1)
def get_encoder():
    return SentenceTransformer(EMBEDDING_MODEL)


class KnowledgeRetriever:
    def __init__(self, path=KNOWLEDGE_BASE_PATH):
        self.path = str(path)
        self.reload()

    def reload(self):
        self.articles = load_articles(self.path)
        texts = [f"{a['title']}. {a['content']}" for a in self.articles]
        self.embeddings = get_encoder().encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return len(self.articles)

    def search(self, question, top_k=TOP_K):
        if not question.strip():
            return []
        vector = get_encoder().encode([question], convert_to_numpy=True, normalize_embeddings=True)[0]
        scores = self.embeddings @ vector
        indices = np.argsort(scores)[::-1][:top_k]
        return [{**self.articles[int(i)], "score": float(scores[i])} for i in indices]
