import csv
import numpy as np

from sentence_transformers import SentenceTransformer

sentence_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def load_csv(filename="movies.csv"):
    with open("movies.csv", "r", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return list(reader)

def save_embeddings(movie_ids, embeddings, filename="movie_embeddings.npz"):
    np.savez_compressed(
        filename, 
        movie_ids=movie_ids, 
        embeddings=embeddings
    )

def main(): 
    movies_data = load_csv()

    embeddings = sentence_model.encode(
        [movie["overview"] for movie in movies_data], 
        show_progress_bar=True, 
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=32
    )

    save_embeddings(movie_ids=[int(movie["id"]) for movie in movies_data], embeddings=embeddings)

if __name__ == "__main__":
    main()
