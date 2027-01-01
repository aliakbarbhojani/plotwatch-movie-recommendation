"""Collect the TMDB movie records used by Plot Watch."""

import csv
import os
import time

import requests
from dotenv import load_dotenv

# Read the API credential from local environment configuration.
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")

# TMDB endpoints used to build the movie dataset.
DISCOVER_URL = "https://api.themoviedb.org/3/discover/movie"
GENRE_URL = "https://api.themoviedb.org/3/genre/movie/list"

def fetch_page(page):
    """Fetch one page of the most-voted movies from TMDB."""
    params = {
        "api_key": API_KEY,
        "sort_by": "vote_count.desc",
        "page": page,
    }
    response = requests.get(DISCOVER_URL, params=params)
    response.raise_for_status()
    return response.json()["results"]


def fetch_genres():
    """Return a lookup from TMDB genre IDs to genre names."""
    response = requests.get(GENRE_URL, params={"api_key": API_KEY})
    response.raise_for_status()

    genre_names = {}
    for genre in response.json()["genres"]:
        genre_names[genre["id"]] = genre["name"]
    return genre_names

def extract_movies(movies, genre_names):
    """Convert TMDB movie results into the fields stored in the CSV."""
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
    """Write the collected movie records to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["id", "title", "overview", "genres", "release_date", "rating", "vote_count", "poster_path"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for movie in movies_data:
            writer.writerow(movie)

# Load the genre lookup once and reuse it for every page of movie results.
genre_names = fetch_genres()

all_movies = []
# Collect the first 250 pages, pausing briefly between API requests.
for page in range(1, 251):
    movies = fetch_page(page)
    time.sleep(0.25)  # Sleep for 250 milliseconds to avoid hitting the rate limit

    movies_data = extract_movies(movies, genre_names)

    print(f"Fetched page {page} of movies...")
    all_movies.extend(movies_data)

# Save one combined dataset after all pages have been processed.
save_csv(all_movies, "movies.csv")
