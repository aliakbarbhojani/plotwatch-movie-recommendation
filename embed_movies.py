import csv
import numpy as np

from sentence_transformers import SentenceTransformer

with open("movies.csv", "r", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    movies_data = [row for row in reader]

sentence_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

embeddings = sentence_model.encode(
    [movie["overview"] for movie in movies_data], 
    show_progress_bar=True, 
    convert_to_numpy=True,
    normalize_embeddings=True, 
    batch_size=32
)

np.savez_compressed(
    "movie_embeddings.npz", 
    movie_ids=[int(movie["id"]) for movie in movies_data], 
    embeddings=embeddings
)

