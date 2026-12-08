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
        assert response.headers["content-type"].startswith("text/html")
        assert "<title>Plenteon</title>" in response.text
        assert "<h1>Plenteon</h1>" in response.text
        assert 'id="button-root"' in response.text
        assert 'id="map-root"' in response.text
        assert 'src="/static/app.js"' in response.text

    @pytest.mark.parametrize(
        ("path", "content_type", "content"),
        [
            ("/static/styles.css", "text/css", "#map"),
            ("/static/app.js", "javascript", "./components/map.js"),
            ("/static/components/button.js", "javascript", "useState"),
            ("/static/components/map.js", "javascript", "tile.openstreetmap.org"),
        ],
    )
    def test_static_files(
        self, client: TestClient, path: str, content_type: str, content: str
    ) -> None:
        response = client.get(path)

        assert response.status_code == 200
        assert content_type in response.headers["content-type"]
        assert content in response.text

    def test_missing_static_file(self, client: TestClient) -> None:
        assert client.get("/static/missing.js").status_code == 404

    def test_health(self, client: TestClient) -> None:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
