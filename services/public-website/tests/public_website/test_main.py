import pytest
from fastapi.testclient import TestClient

from public_website.main import app


class TestRoutes:
    @pytest.fixture
    def client(self) -> TestClient:
        return TestClient(app)

    def test_read_root(self, client: TestClient) -> None:
        response = client.get("/")

        assert response.status_code == 200
        assert response.json() == {"message": "Hello, World!"}

    def test_health(self, client: TestClient) -> None:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
