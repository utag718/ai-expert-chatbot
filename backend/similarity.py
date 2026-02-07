import numpy as np
from sentence_transformers import SentenceTransformer

# Load the same embedding model used earlier
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_query(text: str) -> np.ndarray:
    """
    Convert user problem statement into an embedding
    """
    embedding = model.encode(
        [text],
        normalize_embeddings=True
    )
    return embedding[0]


def cosine_similarity_scores(query_embedding: np.ndarray,
                             expert_embeddings: np.ndarray) -> np.ndarray:
    """
    Compute cosine similarity between query and all expert embeddings
    Since embeddings are normalized, dot product = cosine similarity
    """
    return np.dot(expert_embeddings, query_embedding)
