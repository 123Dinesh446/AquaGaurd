from pathlib import Path
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"


class LocalRAG:
    def __init__(self, knowledge_dir=KNOWLEDGE_DIR):
        self.knowledge_dir = Path(knowledge_dir)

        self.documents = []
        self.vectorizer = None
        self.matrix = None

        self.load_documents()

    def load_documents(self):
        self.documents = []

        if not self.knowledge_dir.exists():
            return

        for file_path in self.knowledge_dir.rglob("*.md"):
            try:
                text = file_path.read_text(
                    encoding="utf-8"
                )

                if text.strip():
                    self.documents.append({
                        "file": file_path.name,
                        "path": str(file_path),
                        "content": text
                    })

            except Exception:
                continue

        if not self.documents:
            return

        corpus = [
            self._clean_text(doc["content"])
            for doc in self.documents
        ]

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000
        )

        self.matrix = self.vectorizer.fit_transform(corpus)

    @staticmethod
    def _clean_text(text):
        text = re.sub(
            r"```.*?```",
            " ",
            text,
            flags=re.DOTALL
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()

    def search(self, query, top_k=3):
        if (
            not query
            or self.vectorizer is None
            or self.matrix is None
        ):
            return []

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.matrix
        )[0]

        ranked = scores.argsort()[::-1]

        results = []

        for index in ranked[:top_k]:
            score = float(scores[index])

            if score <= 0:
                continue

            document = self.documents[index]

            results.append({
                "file": document["file"],
                "content": document["content"],
                "score": round(score, 4)
            })

        return results

    def get_context(self, query, top_k=3):
        results = self.search(
            query,
            top_k=top_k
        )

        if not results:
            return ""

        context_parts = []

        for result in results:
            context_parts.append(
                f"Source: {result['file']}\n"
                f"{result['content']}"
            )

        return "\n\n".join(context_parts)