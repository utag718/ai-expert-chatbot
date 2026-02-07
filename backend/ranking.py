import json
import numpy as np
from pathlib import Path
from typing import List, Dict

from backend.similarity import embed_query, cosine_similarity_scores

EXPERTS_FILE = Path("data/experts.json")
EMBEDDINGS_FILE = Path("data/embeddings.npy")


def load_experts():
    with open(EXPERTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_embeddings():
    return np.load(EMBEDDINGS_FILE)


def rank_experts(problem_statement: str) -> List[Dict]:
    """
    Rank experts based on cosine similarity to the problem statement
    """
    experts = load_experts()
    embeddings = load_embeddings()

    query_embedding = embed_query(problem_statement)
    scores = cosine_similarity_scores(query_embedding, embeddings)

    ranked = []
    for expert, score in zip(experts, scores):
        expert_copy = expert.copy()
        expert_copy["similarity_score"] = float(score)
        ranked.append(expert_copy)

    ranked.sort(key=lambda x: x["similarity_score"], reverse=True)
    return ranked



