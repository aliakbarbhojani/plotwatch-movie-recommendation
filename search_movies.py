"""Find movies whose plot vectors match a plain-English search."""

import numpy as np
import csv

from sentence_transformers import SentenceTransformer

# Use the same model and vector normalization as embed_movies.py.
embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def load_movie_details_by_id(csv_path="movies.csv"):
    """Return CSV movie records keyed by TMDB movie ID."""
    with open(csv_path, "r", encoding="utf-8") as csvfile:
        return {int(row["id"]): row for row in csv.DictReader(csvfile)}

def load_saved_movie_vectors(embeddings_path="movie_embeddings.npz"):
    """Load movie IDs and vectors, which share the same row order."""
    with np.load(embeddings_path) as data:
        movie_ids_by_vector_row = data["movie_ids"]
        movie_vectors = data["embeddings"]
        
    return movie_ids_by_vector_row, movie_vectors

def make_favorite_vector(favorite_movie_ids, movie_vectors, movie_ids_by_vector_row):
    """Return the average vector of the user's favorite movies."""
    if not favorite_movie_ids:
        return None

    favorite_vectors = []

    for favorite_movie_id in favorite_movie_ids:
        vector_row = np.where(movie_ids_by_vector_row == favorite_movie_id)[0][0]
        favorite_vectors.append(movie_vectors[vector_row])

    # Normalize the average vector to match the saved movie vectors.
    avg_vector = np.mean(favorite_vectors, axis=0)
    return avg_vector / np.linalg.norm(avg_vector)

def calc_top_results(movie_vectors, search_vector, movie_ids_by_vector_row, favorite_movie_ids):
    """Return the vector rows of the top 10 movies matching the search vector."""
    similarity_scores = movie_vectors @ search_vector
    ranked_rows = np.argsort(similarity_scores)[::-1]

    top_result_rows = []

    for vector_row in ranked_rows:
        movie_id = int(movie_ids_by_vector_row[vector_row])

        if movie_id in favorite_movie_ids:
            continue  # Skip movies already marked as favorites.

        top_result_rows.append(vector_row)

        if len(top_result_rows) >= 10:
            break

    return top_result_rows

def display_movie_details(movie_details, rank):
    """Print the details of a movie."""
    print(f"\n{rank}. {movie_details['title']}")
    print(f"\nOverview: {movie_details['overview']}")
    print(f"Release Date: {movie_details['release_date']}")
    print(f"Rating: {movie_details['rating']}")
    print(f"Genres: {movie_details['genres']}")


# Movie metadata is keyed by ID; vector rows use the matching ID array.
movie_details_by_id = load_movie_details_by_id()
movie_ids_by_vector_row, movie_vectors = load_saved_movie_vectors()

# Keep favorites selected during this search session.
favorite_movie_ids = []
favorite_movies = []

# Continue prompting until the user enters the exit command.
while True:
    search_description = input("\nEnter your search query ('exit' to quit): ").strip()
    if search_description.lower() == "exit" or search_description.lower() == "quit":
        break

    if not search_description:
        print("Please enter a search query.")
        continue

    # Normalize the request vector to match the saved movie vectors.
    search_vector = embedding_model.encode(
        [search_description],
        convert_to_numpy=True,
        normalize_embeddings=True
        )[0]

    favorite_vector = make_favorite_vector(favorite_movie_ids, movie_vectors, movie_ids_by_vector_row)

    if favorite_vector is None:
        combined_search_vector = search_vector

    else:
        combined_search_vector = (search_vector + favorite_vector)
        combined_search_vector = combined_search_vector / np.linalg.norm(combined_search_vector)

    top_result_rows = calc_top_results(movie_vectors, combined_search_vector, movie_ids_by_vector_row, favorite_movie_ids)
    
    # Map each matching vector row back to its movie metadata.
    for rank, vector_row in enumerate(top_result_rows, start=1):
        result_movie_id = int(movie_ids_by_vector_row[vector_row])
        movie_details = movie_details_by_id[result_movie_id]

        display_movie_details(movie_details, rank)

        # Accept only y/n before recording the user's choice.
        favorite_answer = input("Is this a favorite? (y/n): ").strip().lower()

        while True:
            if favorite_answer in ["y", "n"]:
                break
            else:
                favorite_answer = input("Invalid input. Please enter 'y' or 'n': ").strip().lower()
                
        if favorite_answer == "y" and result_movie_id not in favorite_movie_ids:
            favorite_movie_ids.append(result_movie_id)
            favorite_movies.append((result_movie_id, movie_details["title"]))
            
    # Show the titles selected as favorites during this session.
    print(f"\n\nYour favorite movies: {', '.join(str(movie_id[1]) for movie_id in favorite_movies)}")
