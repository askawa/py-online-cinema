from fastapi.testclient import TestClient


def test_genres_include_movie_counts(client: TestClient) -> None:
    response = client.get("/api/v1/genres")

    assert response.status_code == 200
    genres = response.json()
    assert [genre["name"] for genre in genres] == sorted(
        genre["name"] for genre in genres
    )
    counts = {genre["name"]: genre["movie_count"] for genre in genres}
    assert counts["Drama"] == 4
    assert counts["Sci-Fi"] == 3
    assert counts["Animation"] == 1


def test_lists_paginated_movies_for_genre(client: TestClient) -> None:
    genres = client.get("/api/v1/genres").json()
    drama_id = next(genre["id"] for genre in genres if genre["name"] == "Drama")

    response = client.get(
        f"/api/v1/genres/{drama_id}/movies",
        params={"page_size": 2},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 4
    assert data["pages"] == 2
    assert [movie["name"] for movie in data["items"]] == ["Arrival", "Parasite"]


def test_missing_genre_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/genres/999/movies")

    assert response.status_code == 404
    assert response.json() == {"detail": "Genre not found"}

