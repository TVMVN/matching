from sentence_transformers import SentenceTransformer
import numpy as np

# Load model once
_model = None

# Simple in-memory cache
_embedding_cache = {}


def load_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def get_embedding(text: str) -> np.ndarray:
    """
    Get embedding for a text, using cache if available.
    """
    if not text or not isinstance(text, str):
        return np.zeros(384)

    # Check cache first
    if text in _embedding_cache:
        return _embedding_cache[text]

    # Generate embedding and cache it
    model = load_model()
    embedding = model.encode(text, normalize_embeddings=True)
    _embedding_cache[text] = embedding
    return embedding
