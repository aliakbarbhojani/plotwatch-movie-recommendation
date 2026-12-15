# Plot Watch

Describe what you're in the mood for in plain English, like "slow-burn mystery
with a twist ending", and get movies whose plots actually match, not just
movies with the same genre tag.

**Status:** work in progress.

## Done so far

- `fetch.py` collects the 5,000 most-voted movies from TMDB (title, plot
  summary, genres, release date, rating, poster) into `movies.csv`.

## Coming next

- Turn every plot summary into an embedding and search them with plain-English requests.
- A FastAPI web app with posters, summaries and trailers.
- One line from an LLM on why each pick fits you.
- An accuracy score from a set of test requests.

## Run it

1. `py -3.13 -m venv venv`, activate it, then `pip install -r requirements.txt`
2. Get a free API key from TMDB and put it in `.env` as `TMDB_API_KEY=your_key`
3. `py fetch.py`

## Credits

This product uses the TMDB API but is not endorsed or certified by TMDB.