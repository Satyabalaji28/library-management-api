from .conftest import client


def test_get_books():
    response = client.get("/books")

    assert response.status_code == 200