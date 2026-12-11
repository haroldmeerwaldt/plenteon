from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from playwright.sync_api import Page, Request, Response, Route, expect
from public_website.main import app


class TestHomepage:
    @pytest.fixture
    def homepage(self, page: Page) -> Iterator[Page]:
        with TestClient(app) as client:
            failed_requests: list[str] = []
            http_errors: list[str] = []

            def serve_request(route: Route) -> None:
                response = client.get(route.request.url)
                route.fulfill(
                    status=response.status_code,
                    headers=dict(response.headers),
                    body=response.content,
                )

            def record_failed_request(request: Request) -> None:
                if request.failure != "net::ERR_ABORTED":
                    failed_requests.append(f"{request.url}: {request.failure}")

            def record_http_error(response: Response) -> None:
                if response.status >= 400:
                    http_errors.append(f"{response.url}: HTTP {response.status}")

            page.route("http://testserver/**", serve_request)
            page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
            page.on("requestfailed", record_failed_request)
            page.on("response", record_http_error)
            page.goto("http://testserver/")
            if http_errors:
                pytest.fail(f"HTTP errors: {http_errors}; network errors: {failed_requests}")
            if failed_requests:
                pytest.skip(f"Network errors: {failed_requests}")
            yield page

    def test_click_button(self, homepage: Page) -> None:
        button = homepage.locator("#button-root").get_by_role("button")
        expect(button).to_have_text("Clicked 0 times")
        button.click()
        expect(button).to_have_text("Clicked 1 times")

    def test_scroll_map(self, homepage: Page) -> None:
        map_element = homepage.locator("#map")
        initial_zoom_level = 7
        first_tile = map_element.locator(f".leaflet-tile[src*='/{initial_zoom_level}/']").first
        expect(first_tile).to_be_attached()

        map_element.hover()
        homepage.mouse.wheel(0, -100)

        homepage.wait_for_function(
            f"""() => Array.from(document.querySelectorAll("#map .leaflet-tile[src]"))
                .some(tile => Number(new URL(tile.src).pathname.split("/")[1]) > {initial_zoom_level})""",
            timeout=5000,
        )
