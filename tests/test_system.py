from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_docs_require_valid_basic_auth(client: TestClient) -> None:
    unauthorized = client.get("/docs")
    wrong_credentials = client.get("/docs", auth=("admin", "wrong"))
    authorized = client.get("/docs", auth=("admin", "change-me"))

    assert unauthorized.status_code == 401
    assert unauthorized.headers["www-authenticate"] == "Basic"
    assert wrong_credentials.status_code == 401
    assert authorized.status_code == 200
    assert "Online Cinema API documentation" in authorized.text


def test_openapi_schema_is_protected_and_complete(client: TestClient) -> None:
    assert client.get("/openapi.json").status_code == 401

    response = client.get("/openapi.json", auth=("admin", "change-me"))

    assert response.status_code == 200
    schema = response.json()
    assert schema["openapi"].startswith("3.")
    assert "/api/v1/movies" in schema["paths"]
    assert "/api/v1/movies/search" in schema["paths"]
    assert "/api/v1/genres/{genre_id}/movies" in schema["paths"]

