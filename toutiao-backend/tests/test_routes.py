import pytest


@pytest.mark.parametrize(
    "method, path, expected_status, expected_body",
    [
        pytest.param("GET", "/health", 200, {"status": "ok"}, id="health"),
        pytest.param("GET", "/", 200, {"message": "Hello World"}, id="root"),
        pytest.param(
            "GET", "/missing-route", 404,
            {"code": 404, "message": "Not Found", "data": None},
            id="unknown-route",
        ),
        pytest.param(
            "POST", "/health", 405,
            {"code": 405, "message": "Method Not Allowed", "data": None},
            id="wrong-method",
        ),
    ],
)
def test_routes(client, method, path, expected_status, expected_body):
    response = client.request(method, path)

    assert response.status_code == expected_status
    assert response.json() == expected_body
