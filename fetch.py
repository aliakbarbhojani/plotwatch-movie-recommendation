"""Download movie information from TMDB and save it for Plot Watch."""

import csv
import os
import time

import requests
from dotenv import load_dotenv

# Load the TMDB key from the local .env file.
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")

# TMDB addresses used to get movie and genre information.
DISCOVER_URL = "https://api.themoviedb.org/3/discover/movie"
GENRE_URL = "https://api.themoviedb.org/3/genre/movie/list"

def fetch_page(page):
    """Get one page of the most-voted movies from TMDB."""
    params = {
        "api_key": API_KEY,
        "sort_by": "vote_count.desc",
        "page": page,
    }
    response = requests.get(DISCOVER_URL, params=params)
    response.raise_for_status()
    return response.json()["results"]


def fetch_genres():
    """Make a dictionary that turns TMDB genre IDs into names."""
    response = requests.get(GENRE_URL, params={"api_key": API_KEY})
    response.raise_for_status()

    genre_names = {}
    for genre in response.json()["genres"]:
        genre_names[genre["id"]] = genre["name"]
    return genre_names

def extract_movies(movies, genre_names):
    """Keep the movie details Plot Watch uses from each TMDB result."""
    movies_data = []

    for movie in movies:
        if not movie['overview']:
            continue  # Skip movies without an overview

        movie_genres = [genre_names[genre_id] for genre_id in movie["genre_ids"]]

        movies_data.append({
            "id": movie["id"],
            "title": movie["title"],
            "overview": movie["overview"],
            "genres": ", ".join(movie_genres),
            "release_date": movie["release_date"],
            "rating": movie["vote_average"],
            "vote_count": movie["vote_count"],
            "poster_path": movie["poster_path"],
        })

    return movies_data

def save_csv(movies_data, filename):
    """Write the collected movie details to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["id", "title", "overview", "genres", "release_date", "rating", "vote_count", "poster_path"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for movie in movies_data:
            writer.writerow(movie)

# Get genre names once so each movie's genre IDs can be turned into names.
genre_names = fetch_genres()

all_movies = []
# Download 250 pages and pause briefly between requests.
for page in range(1, 251):
    movies = fetch_page(page)
    time.sleep(0.25)  # Sleep for 250 milliseconds to avoid hitting the rate limit

    movies_data = extract_movies(movies, genre_names)

    print(f"Fetched page {page} of movies...")
    all_movies.extend(movies_data)

# Save all collected movie details after the download finishes.
save_csv(all_movies, "movies.csv")
