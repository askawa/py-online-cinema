# Online Cinema API

A compact FastAPI project that implements six catalog features from the Online
Cinema specification. The scope intentionally focuses on movie discovery and
keeps the application simple enough to run and review locally.

## Implemented Features

1. Browse the movie catalog with pagination.
2. View detailed movie information.
3. Search by movie title, description, actor, or director.
4. Filter by release year, IMDb rating range, and genre.
5. Sort by name, price, year, IMDb rating, or popularity.
6. View genres with movie counts and browse movies in a selected genre.

The project does not include registration, payments, orders, Celery, or external
email services. Those modules are outside the selected FLEX scope.

## Technology Stack

- Python 3.12+
- FastAPI
- SQLAlchemy 2
- SQLite
- Pydantic
- Poetry
- pytest and pytest-cov
- Ruff
- GitHub Actions

## Project Structure

```text
app/
├── routes/        # HTTP endpoints
├── services/      # Query and business logic
├── config.py      # Environment-based settings
├── database.py    # SQLAlchemy engine and sessions
├── docs.py        # Protected Swagger and OpenAPI routes
├── main.py        # FastAPI application
├── models.py      # Database models and relationships
├── schemas.py     # Response schemas
└── seed.py        # Demonstration catalog data
tests/             # Endpoint and service tests
```

## Database Model

The catalog contains the following entities:

- `Movie`
- `Genre`
- `Star`
- `Director`
- `Certification`

Movies have many-to-many relationships with genres, stars, and directors. Each
movie has one certification. The combination of movie name, year, and duration
is unique.

## Local Setup

### 1. Install Poetry

Follow the official Poetry installation instructions if Poetry is not already
available on your computer.

### 2. Install dependencies

```bash
poetry install
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Default development settings:

```env
DATABASE_URL=sqlite:///./online_cinema.sqlite3
DOCS_USERNAME=admin
DOCS_PASSWORD=change-me
```

Change the documentation password before using the application outside local
development.

### 4. Start the API

```bash
poetry run uvicorn app.main:app --reload --env-file .env
```

The API is available at `http://127.0.0.1:8000`.

The SQLite tables are created automatically when the application starts. An
empty database is populated with eight demonstration movies.

## Swagger Documentation

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

The documentation is protected with HTTP Basic authentication. Use the values
from `DOCS_USERNAME` and `DOCS_PASSWORD`. With the default local configuration,
the credentials are `admin` and `change-me`.

The protected OpenAPI schema is available at `/openapi.json`.

## API Endpoints

All catalog endpoints use the `/api/v1` prefix.

### Browse movies

```http
GET /api/v1/movies
```

Available query parameters:

| Parameter | Type | Description |
| --- | --- | --- |
| `page` | integer | Page number, starting from 1. |
| `page_size` | integer | Items per page, from 1 to 50. |
| `year` | integer | Exact release year. |
| `min_imdb` | number | Minimum IMDb rating from 0 to 10. |
| `max_imdb` | number | Maximum IMDb rating from 0 to 10. |
| `genre` | string | Case-insensitive genre name. |
| `ordering` | string | Sorting option described below. |

Supported ordering values:

- `name`
- `price` or `-price`
- `year` or `-year`
- `imdb` or `-imdb`
- `popularity` or `-popularity`

A leading `-` means descending order.

Example:

```bash
curl "http://127.0.0.1:8000/api/v1/movies?genre=Sci-Fi&min_imdb=8.5&ordering=-imdb"
```

### View movie details

```http
GET /api/v1/movies/{movie_id}
```

Returns the movie together with its certification, genres, actors, and
directors. A missing movie returns `404 Not Found`.

### Search movies

```http
GET /api/v1/movies/search?q={text}
```

The `q` value must contain at least two characters. Search is case-insensitive
and checks the title, description, actors, and directors.

Example:

```bash
curl "http://127.0.0.1:8000/api/v1/movies/search?q=Nolan"
```

### List genres

```http
GET /api/v1/genres
```

Returns every genre and its `movie_count` value.

### Browse movies in a genre

```http
GET /api/v1/genres/{genre_id}/movies
```

Supports the `page` and `page_size` parameters. A missing genre returns
`404 Not Found`.

### Health check

```http
GET /health
```

Returns `{"status": "ok"}` when the API is running.

## Response and Validation Rules

Paginated endpoints return:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 10,
  "pages": 0
}
```

FastAPI returns `422 Unprocessable Content` for invalid query parameters. The
catalog also rejects a request where `min_imdb` is greater than `max_imdb`.

## Tests and Coverage

Run the complete test suite:

```bash
poetry run pytest
```

The pytest configuration automatically:

- measures branch coverage for the `app` package;
- displays uncovered lines in the terminal;
- fails when total coverage is below 90%.

The current suite contains 35 tests and reaches approximately 99% coverage.

Generate an HTML coverage report when needed:

```bash
poetry run pytest --cov-report=html
```

Open `htmlcov/index.html` in a browser to inspect the report.

## Code Quality

Run Ruff locally:

```bash
poetry run ruff check .
```

GitHub Actions runs Ruff and the complete pytest suite for every push and pull
request.

## Development Branches

The work is separated into focused branches:

- `feature/project-setup`
- `feature/movie-models`
- `feature/movie-catalog`
- `feature/search-filter-sort`
- `feature/genres`
- `feature/tests`
- `docs/readme-swagger`

