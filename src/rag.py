"""
Retrieval-Augmented Generation (RAG) berbasis Knowledge Base lokal (Modul 7).
Menggunakan TF-IDF + Cosine Similarity untuk mengambil modus penipuan paling relevan
beserta sitasi sumber guna mengurangi halusinasi.
"""

import json
from pathlib import Path
from typing import Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"


class ScamKnowledgeBaseRAG:
    def __init__(self, kb_path: Path = KB_PATH) -> None:
        with open(kb_path, "r", encoding="utf-8") as f:
            self.documents: list[dict[str, Any]] = json.load(f)

        corpus = [
            f"{doc['judul']} {doc['ringkasan']} {' '.join(doc['indikator_kunci'])}"
            for doc in self.documents
        ]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        self.doc_matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 2) -> list[dict[str, Any]]:
        """Mengambil top-k dokumen modus paling relevan terhadap pesan masuk."""
        if not query.strip():
            return []

        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.doc_matrix).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]

        results = []
        for idx in ranked_indices:
            doc = self.documents[int(idx)]
            results.append(
                {
                    "id": doc["id"],
                    "judul": doc["judul"],
                    "kategori_risiko": doc["kategori_risiko"],
                    "sumber": doc["sumber"],
                    "ringkasan": doc["ringkasan"],
                    "skor_kemiripan": round(float(scores[int(idx)]), 3),
                }
            )
        return results

    @staticmethod
    def format_context(retrieved_docs: list[dict[str, Any]]) -> str:
        """Memformat hasil retrieval menjadi blok konteks terstruktur untuk prompt."""
        if not retrieved_docs:
            return "Tidak ada referensi modus spesifik yang cocok."

        lines = []
        for doc in retrieved_docs:
            lines.append(
                f"- [{doc['id']}] {doc['judul']} (Risiko umum: {doc['kategori_risiko']}, "
                f"Sumber: {doc['sumber']}): {doc['ringkasan']}"
            )
        return "\n".join(lines)
