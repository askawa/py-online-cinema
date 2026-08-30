import pytest
from fastapi.testclient import TestClient


def test_catalog_returns_paginated_movies(client: TestClient) -> None:
    response = client.get("/api/v1/movies", params={"page": 2, "page_size": 3})

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 8
    assert data["page"] == 2
    assert data["page_size"] == 3
    assert data["pages"] == 3
    assert [movie["name"] for movie in data["items"]] == [
        "Parasite",
        "Spirited Away",
        "The Grand Budapest Hotel",
    ]


def test_empty_page_keeps_pagination_metadata(client: TestClient) -> None:
    response = client.get("/api/v1/movies", params={"page": 10})

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["pages"] == 1


@pytest.mark.parametrize(
    ("params", "expected_status"),
    [
        ({"page": 0}, 422),
        ({"page_size": 0}, 422),
        ({"page_size": 51}, 422),
        ({"ordering": "unknown"}, 422),
    ],
)
def test_catalog_validates_query_parameters(
    client: TestClient,
    params: dict,
    expected_status: int,
) -> None:
    assert client.get("/api/v1/movies", params=params).status_code == expected_status


def test_movie_details_include_related_data(client: TestClient) -> None:
    response = client.get("/api/v1/movies/1")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Inception"
    assert isinstance(data["price"], float)
    assert isinstance(data["gross"], float)
    assert data["certification"]["name"] == "PG-13"
    assert {genre["name"] for genre in data["genres"]} == {"Action", "Sci-Fi"}
    assert data["directors"][0]["name"] == "Christopher Nolan"
    assert data["stars"][0]["name"] == "Leonardo DiCaprio"


def test_missing_movie_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/movies/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Movie not found"}


@pytest.mark.parametrize(
    ("query", "expected_name"),
    [
        ("matrix", "The Matrix"),
        ("ruthless", "Whiplash"),
        ("DiCaprio", "Inception"),
        ("Villeneuve", "Arrival"),
        ("Daniel Craig", "Knives Out"),
        ("Rumi Hiiragi", "Spirited Away"),
    ],
)
def test_searches_across_supported_fields(
    client: TestClient,
    query: str,
    expected_name: str,
) -> None:
    response = client.get("/api/v1/movies/search", params={"q": query})

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["name"] == expected_name


def test_search_validates_query_length(client: TestClient) -> None:
    assert client.get("/api/v1/movies/search", params={"q": "x"}).status_code == 422


@pytest.mark.parametrize(
    ("params", "expected_names"),
    [
        ({"year": 2014}, ["The Grand Budapest Hotel", "Whiplash"]),
        ({"min_imdb": 8.7}, ["Inception", "The Matrix"]),
        ({"max_imdb": 8.0}, ["Arrival", "Knives Out"]),
        (
            {"genre": "DRAMA"},
            ["Arrival", "Parasite", "The Grand Budapest Hotel", "Whiplash"],
        ),
        (
            {"genre": "sci-fi", "min_imdb": 8.5},
            ["Inception", "The Matrix"],
        ),
    ],
)
def test_filters_movies(
    client: TestClient,
    params: dict,
    expected_names: list[str],
) -> None:
    response = client.get("/api/v1/movies", params=params)

    assert response.status_code == 200
    assert [movie["name"] for movie in response.json()["items"]] == expected_names


def test_rejects_reversed_imdb_range(client: TestClient) -> None:
    response = client.get(
        "/api/v1/movies",
        params={"min_imdb": 9, "max_imdb": 8},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "min_imdb cannot be greater than max_imdb"


@pytest.mark.parametrize(
    ("ordering", "field", "reverse"),
    [
        ("price", "price", False),
        ("-price", "price", True),
        ("year", "year", False),
        ("-year", "year", True),
        ("imdb", "imdb", False),
        ("-imdb", "imdb", True),
        ("popularity", "votes", False),
        ("-popularity", "votes", True),
    ],
)
def test_sorts_movies(
    client: TestClient,
    ordering: str,
    field: str,
    reverse: bool,
) -> None:
    response = client.get("/api/v1/movies", params={"ordering": ordering})

    assert response.status_code == 200
    values = [float(movie[field]) for movie in response.json()["items"]]
    assert values == sorted(values, reverse=reverse)
