"""BM25-based financial situation memory for agent learning."""

import re
from typing import List, Tuple, Optional

from rank_bm25 import BM25Okapi


class FinancialSituationMemory:
    """Memory system that stores past market situations and agent reflections.

    Uses BM25 lexical similarity to retrieve relevant past experiences.
    No embeddings, no API calls, works fully offline.
    """

    def __init__(self, name: str, config: dict = None):
        self.name = name
        self.config = config or {}
        self.documents: List[str] = []
        self.recommendations: List[str] = []
        self._index: Optional[BM25Okapi] = None

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple whitespace + punctuation tokenization with lowercasing."""
        return re.findall(r'\b\w+\b', text.lower())

    def _rebuild_index(self):
        """Rebuild the BM25 index from current documents."""
        if self.documents:
            tokenized = [self._tokenize(doc) for doc in self.documents]
            self._index = BM25Okapi(tokenized)
        else:
            self._index = None

    def add_situations(self, situations_and_advice: List[Tuple[str, str]]):
        """Add situation-advice pairs to memory.

        Args:
            situations_and_advice: List of (situation_description, advice/reflection) tuples.
        """
        for situation, advice in situations_and_advice:
            self.documents.append(situation)
            self.recommendations.append(advice)
        self._rebuild_index()

    def get_memories(self, current_situation: str, n_matches: int = 1) -> List[dict]:
        """Retrieve the most similar past situations.

        Args:
            current_situation: Current market situation description.
            n_matches: Number of matches to return.

        Returns:
            List of dicts with matched_situation, recommendation, similarity_score.
        """
        if not self._index or not self.documents:
            return []

        query_tokens = self._tokenize(current_situation)
        scores = self._index.get_scores(query_tokens)

        # Normalize scores to 0-1 range
        max_score = max(scores) if max(scores) > 0 else 1.0
        normalized = [s / max_score for s in scores]

        # Get top-N indices
        indexed_scores = sorted(
            enumerate(normalized), key=lambda x: x[1], reverse=True
        )[:n_matches]

        results = []
        for idx, score in indexed_scores:
            if score > 0:
                results.append({
                    "matched_situation": self.documents[idx],
                    "recommendation": self.recommendations[idx],
                    "similarity_score": round(score, 4),
                })

        return results

    def clear(self):
        """Clear all stored memories."""
        self.documents.clear()
        self.recommendations.clear()
        self._index = None

    def get_all_data(self) -> List[Tuple[str, str]]:
        """Return all stored situation-advice pairs for serialization."""
        return list(zip(self.documents, self.recommendations))
