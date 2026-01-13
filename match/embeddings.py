from sentence_transformers import SentenceTransformer
import numpy as np
import diskcache

# Load model once
_model = None

# Persistent disk cache
_cache = diskcache.Cache(".embedding_cache")


def load_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def get_embedding(text: str) -> np.ndarray:
    """
    Get embedding for text, using persistent disk cache.
    """
    if not text or not isinstance(text, str):
        return np.zeros(384)

    # Check disk cache first
    if text in _cache:
        return _cache[text]

    # Generate embedding and store in cache
    model = load_model()
    embedding = model.encode(text, normalize_embeddings=True)
    _cache[text] = embedding
    return embedding
