"""
Embedding Engine — wraps a Sentence-Transformers model to produce dense
vector embeddings used for semantic similarity scoring and FAISS indexing.
"""
import logging
from functools import lru_cache
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings
from app.core.exceptions import EmbeddingGenerationError

logger = logging.getLogger(__name__)


class EmbeddingEngine:
    """Loads a SentenceTransformer model once and reuses it for all requests."""

    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.SENTENCE_TRANSFORMER_MODEL
        self._model = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info("Loading sentence-transformer model '%s'...", self.model_name)
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_text(self, text: str) -> np.ndarray:
        if not text or not text.strip():
            raise EmbeddingGenerationError("Cannot generate embedding for empty text.")
        try:
            vector = self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
            return vector
        except Exception as exc:
            raise EmbeddingGenerationError(f"Failed to generate embedding: {exc}") from exc

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        try:
            return self.model.encode(
                texts, convert_to_numpy=True, normalize_embeddings=True, batch_size=16
            )
        except Exception as exc:
            raise EmbeddingGenerationError(f"Failed to generate batch embeddings: {exc}") from exc

    def semantic_similarity(self, text_a: str, text_b: str) -> float:
        """Return cosine similarity between two texts, scaled to [0, 1]."""
        vec_a = self.embed_text(text_a).reshape(1, -1)
        vec_b = self.embed_text(text_b).reshape(1, -1)
        score = cosine_similarity(vec_a, vec_b)[0][0]
        # Cosine similarity on normalized embeddings is already in [-1, 1];
        # clip and rescale defensively to [0, 1] for downstream scoring.
        return float(max(0.0, min(1.0, score)))


@lru_cache()
def get_embedding_engine() -> EmbeddingEngine:
    return EmbeddingEngine()


embedding_engine = get_embedding_engine()
