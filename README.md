# Online Cinema API

Simple FastAPI service that implements six movie catalog features from the
Online Cinema FLEX specification.

## Features

- Paginated movie catalog.
- Detailed movie information.
- Search by title, description, actor, or director.
- Filters by year, IMDb rating, and genre.
- Sorting by price, year, IMDb rating, and popularity.
- Genre list with movie counts and movies by genre.

## Technologies

Python 3.12, FastAPI, SQLAlchemy, SQLite, Poetry, pytest, pytest-cov, Ruff, and
GitHub Actions.

## Installation

```bash
poetry install
cp .env.example .env
poetry run uvicorn app.main:app --reload --env-file .env
```

The application creates the SQLite database automatically and adds eight sample
movies.

## API Documentation

Swagger UI: `http://127.0.0.1:8000/docs`

Swagger is protected with HTTP Basic authentication. Default local credentials:

```text
username: admin
password: change-me
```

Credentials can be changed using `DOCS_USERNAME` and `DOCS_PASSWORD` in `.env`.

## Main Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/v1/movies` | Catalog, filters, sorting, and pagination |
| GET | `/api/v1/movies/{movie_id}` | Movie details |
| GET | `/api/v1/movies/search?q=text` | Movie search |
| GET | `/api/v1/genres` | Genres with movie counts |
| GET | `/api/v1/genres/{genre_id}/movies` | Movies in a genre |
| GET | `/health` | Service health check |

Example with filters and sorting:

```text
/api/v1/movies?genre=Sci-Fi&min_imdb=8.5&ordering=-imdb
```

Available ordering values: `name`, `price`, `year`, `imdb`, and `popularity`.
Add `-` before a value for descending order.

## Tests

```bash
poetry run pytest
poetry run ruff check .
```

The project contains 35 tests and has approximately 99% test coverage. The test
suite fails when coverage drops below 90%.

