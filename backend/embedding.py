import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Paths
EXPERTS_FILE = Path("data/experts.json")
EMBEDDINGS_FILE = Path("data/embeddings.npy")

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def load_expert_texts():
    """
    Load derived text profiles from experts.json
    """
    with open(EXPERTS_FILE, "r", encoding="utf-8") as f:
        experts = json.load(f)

    texts = []
    for expert in experts:
        text = expert.get("derived_text_profile", "")
        texts.append(text)

    return texts


def generate_embeddings(texts):
    """
    Generate embeddings for a list of texts
    """
    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        normalize_embeddings=True
    )
    return embeddings


if __name__ == "__main__":
    print("📥 Loading expert profiles...")
    texts = load_expert_texts()

    print(f"🔢 Generating embeddings for {len(texts)} experts...")
    embeddings = generate_embeddings(texts)

    print("💾 Saving embeddings...")
    np.save(EMBEDDINGS_FILE, embeddings)

    print(f"✅ Embeddings saved to {EMBEDDINGS_FILE}")
