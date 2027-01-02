"""Create reusable vector embeddings for movie plot summaries."""

import csv
import numpy as np

from sentence_transformers import SentenceTransformer

# This is also the model used later to embed search requests.
sentence_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def load_csv(filename="movies.csv"):
    """Read the movie records that will be embedded."""
    with open("movies.csv", "r", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return list(reader)

def save_embeddings(movie_ids, embeddings, filename="movie_embeddings.npz"):
    """Save movie IDs alongside their vectors for later lookup."""
    np.savez_compressed(
        filename, 
        movie_ids=movie_ids, 
        embeddings=embeddings
    )

def main(): 
    """Encode every plot summary and save the resulting vectors."""
    movies_data = load_csv()

    # Keep the vectors in the same order as the movie IDs saved below.
    embeddings = sentence_model.encode(
        [movie["overview"] for movie in movies_data], 
        show_progress_bar=True, 
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=32
    )

    # Normalized vectors make dot products usable as cosine-similarity scores.
    save_embeddings(movie_ids=[int(movie["id"]) for movie in movies_data], embeddings=embeddings)

if __name__ == "__main__":
    main()
