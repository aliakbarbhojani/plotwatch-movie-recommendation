import numpy as np
import csv

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def load_csv(filename="movies.csv"):
    with open(filename, "r", encoding="utf-8") as csvfile:
        return {int(row["id"]): row for row in csv.DictReader(csvfile)}

def load_embeddings(filename="movie_embeddings.npz"):
    with np.load(filename) as data:
        movie_ids = data["movie_ids"]
        movie_embeddings = data["embeddings"]
        
    return movie_ids, movie_embeddings

movie_id_data = load_csv()
movie_ids, movie_embeddings = load_embeddings()

while True:
    query = input("Enter your search query (exit to quit): ").strip()
    if query.lower() == "exit":
        break

    if not query:
        print("Please enter a search query.")
        continue

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
        )[0]

    similarities = movie_embeddings @ query_embedding
    top_indices = np.argsort(similarities)[::-1][:10]  # Get indices of top 10 most similar movies

    for rank, index in enumerate(top_indices, start=1):
        movie_id = movie_ids[index]
        movie_data = movie_id_data[movie_id]
        print(f"""\n\n{rank}. {movie_data['title']} \n\nOverview: {movie_data['overview']} 
              \nRelease Date: {movie_data['release_date']}, \nRating: {movie_data['rating']}, \nGenres: {movie_data['genres']}""")



