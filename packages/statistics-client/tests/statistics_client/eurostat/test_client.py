from collections.abc import AsyncGenerator
from copy import deepcopy
from dataclasses import dataclass, field

import httpx
import pytest
from pytest_mock import MockerFixture
from statistics_client.eurostat.client import EurostatClient
from statistics_client.eurostat.parsing import parse_catalogue, parse_series

_CATALOGUE = (
    '"title"\t"code"\t"type"\n'
    '"Missing code"\t""\t"dataset"\n'
    '"Example dataset"\t"demo"\t"dataset"\n'
    '"Example dataset"\t"demo"\t"dataset"\n'
    '"Example folder"\t"folder"\t"folder"\n'
)
_SERIES: dict[str, object] = {
    "label": "Example series",
    "id": ["geo", "unit", "time"],
    "size": [1, 1, 3],
    "dimension": {
        "geo": {"category": {"index": {"NL": 0}}},
        "unit": {"category": {"index": {"PC": 0}}},
        "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
    },
    "value": {"0": 1.5, "2": 3.5},
}


@dataclass
class MockEurostatApi:
    catalogue_text: str = _CATALOGUE
    catalogue_status: int = 200
    statistics_payload: object = field(default_factory=lambda: deepcopy(_SERIES))
    statistics_status: int = 200
    requests: list[httpx.Request] = field(default_factory=list)


class TestEurostatClient:
    @pytest.fixture
    def anyio_backend(self) -> str:
        return "asyncio"

    @pytest.fixture
    def api(self) -> MockEurostatApi:
        return MockEurostatApi()

    @pytest.fixture
    async def client(self, api: MockEurostatApi) -> AsyncGenerator[EurostatClient]:
        def handler(request: httpx.Request) -> httpx.Response:
            api.requests.append(request)
            if request.url.path.endswith("/toc/txt"):
                return httpx.Response(api.catalogue_status, text=api.catalogue_text)
            return httpx.Response(api.statistics_status, json=api.statistics_payload)

        http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        yield EurostatClient(http_client)
        await http_client.aclose()

    @pytest.mark.anyio
    async def test_fetch_series_by_dataset_title(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        result = await client.fetch_series("Example dataset", {"geo": "NL", "unit": "PC"})
        await client.fetch_series("demo", {"geo": "NL", "unit": "PC"})

        assert client.name == "Eurostat"
        assert result.dataset_name == "Example series"
        assert result.dimensions == {"geo": "NL", "unit": "PC"}
        assert result.period == ["2022", "2023", "2024"]
        assert result.values == [1.5, None, 3.5]
        assert len(api.requests) == 3
        assert api.requests[1].url.params["geo"] == "NL"
        assert api.requests[1].url.params["lang"] == "en"
        await client.aclose()

    @pytest.mark.anyio
    async def test_fetch_series_rejects_reserved_language_filter(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        with pytest.raises(ValueError, match="reserved"):
            await client.fetch_series("demo", {"lang": "fr"})
        assert not api.requests

    @pytest.mark.anyio
    async def test_fetch_series_rejects_unknown_dataset(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        with pytest.raises(ValueError, match="Unknown or ambiguous"):
            await client.fetch_series("missing", {})
        assert len(api.requests) == 1

    @pytest.mark.anyio
    async def test_fetch_series_rejects_ambiguous_series(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        api.statistics_payload = {
            **_SERIES,
            "size": [1, 2, 3],
            "dimension": {
                "geo": {"category": {"index": {"NL": 0}}},
                "unit": {"category": {"index": {"PC": 0, "USD": 1}}},
                "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
            },
        }

        with pytest.raises(ValueError, match="select one series"):
            await client.fetch_series("demo", {"geo": "NL"})

    @pytest.mark.anyio
    async def test_fetch_series_rejects_unknown_filter_dimension(
        self, client: EurostatClient
    ) -> None:
        with pytest.raises(ValueError, match="does not match"):
            await client.fetch_series("demo", {"unknown": "value"})

    @pytest.mark.anyio
    async def test_fetch_series_rejects_unknown_dimension_value(
        self, client: EurostatClient
    ) -> None:
        with pytest.raises(ValueError, match="Unknown value"):
            await client.fetch_series("demo", {"geo": "XX", "unit": "PC"})

    @pytest.mark.anyio
    async def test_fetch_series_raises_catalogue_http_errors(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        api.catalogue_status = 503

        with pytest.raises(httpx.HTTPStatusError):
            await client.fetch_series("demo", {})

    @pytest.mark.anyio
    async def test_fetch_series_rejects_ambiguous_catalogue_title(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        api.catalogue_text = (
            '"title"\t"code"\t"type"\n'
            '"Shared title"\t"first"\t"dataset"\n'
            '"Shared title"\t"second"\t"dataset"\n'
        )

        with pytest.raises(ValueError, match="Unknown or ambiguous"):
            await client.fetch_series("Shared title", {})

    @pytest.mark.anyio
    async def test_fetch_series_raises_statistics_http_errors(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        api.statistics_status = 503

        with pytest.raises(httpx.HTTPStatusError):
            await client.fetch_series("demo", {"geo": "NL", "unit": "PC"})

    @pytest.mark.anyio
    async def test_aclose_closes_owned_http_client(self, mocker: MockerFixture) -> None:
        http_client = mocker.create_autospec(httpx.AsyncClient, instance=True)
        mocker.patch(
            "statistics_client.eurostat.client.httpx.AsyncClient", return_value=http_client
        )
        client = EurostatClient()

        await client.aclose()

        http_client.aclose.assert_awaited_once()

    @pytest.mark.anyio
    async def test_fetch_series_skips_other_dimensions(
        self, client: EurostatClient, api: MockEurostatApi
    ) -> None:
        api.statistics_payload = {
            **_SERIES,
            "size": [2, 1, 3],
            "dimension": {
                "geo": {"category": {"index": {"NL": 0, "BE": 1}}},
                "unit": {"category": {"index": {"PC": 0}}},
                "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
            },
            "value": {"0": 1.5, "3": 9.0},
        }

        result = await client.fetch_series("demo", {"geo": "NL", "unit": "PC"})

        assert result.values == [1.5, None, None]


class TestEurostatParser:
    def test_parse_catalogue_includes_codes_and_titles(self) -> None:
        catalogue = parse_catalogue(_CATALOGUE)

        assert catalogue["demo"] == ("demo", "Example dataset")
        assert catalogue["example dataset"] == ("demo", "Example dataset")
        assert "folder" not in catalogue

    def test_parse_catalogue_marks_ambiguous_names(self) -> None:
        catalogue = parse_catalogue(
            '"title"\t"code"\t"type"\n'
            '"Shared title"\t"first"\t"dataset"\n'
            '"Shared title"\t"second"\t"dataset"\n'
        )

        assert catalogue["shared title"] is None

    @pytest.mark.parametrize(
        ("payload", "exception"),
        [
            (None, TypeError),
            ([], TypeError),
            ({"id": ["geo"]}, ValueError),
            (
                {
                    "id": ["geo", "time"],
                    "size": [1, 1],
                    "dimension": {"geo": {"category": {"index": {"NL": 0}}}},
                },
                ValueError,
            ),
        ],
    )
    def test_parse_series_rejects_incomplete_response(
        self, payload: object, exception: type[Exception]
    ) -> None:
        with pytest.raises(exception):
            parse_series(payload, {}, "Fallback")

    @pytest.mark.parametrize(
        ("payload", "filters", "message"),
        [
            (
                {
                    **_SERIES,
                    "size": [0, 1, 3],
                },
                {},
                "dimension sizes",
            ),
            (
                _SERIES,
                {"unknown": "value"},
                "does not match",
            ),
            (
                {
                    **_SERIES,
                    "dimension": {
                        "geo": {"category": {"index": {"NL": "zero"}}},
                        "unit": {"category": {"index": {"PC": 0}}},
                        "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
                    },
                },
                {},
                "invalid categories",
            ),
            (
                {
                    **_SERIES,
                    "size": [1, 1, 4],
                },
                {},
                "inconsistent category sizes",
            ),
            (
                {
                    **_SERIES,
                    "dimension": {
                        "geo": {"category": {"index": {"NL": 1}}},
                        "unit": {"category": {"index": {"PC": 0}}},
                        "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
                    },
                },
                {},
                "invalid category positions",
            ),
            (
                _SERIES,
                {"geo": "XX", "unit": "PC"},
                "Unknown value",
            ),
        ],
    )
    def test_parse_series_rejects_invalid_dimensions(
        self, payload: object, filters: dict[str, str], message: str
    ) -> None:
        with pytest.raises(ValueError, match=message):
            parse_series(payload, filters, "Fallback")

    @pytest.mark.parametrize(
        ("observations", "message"),
        [
            ({"bad": 1}, "invalid observation index"),
            ({"3": 1}, "out-of-range"),
            ({"0": "not a number"}, "non-numeric"),
        ],
    )
    def test_parse_series_rejects_invalid_observations(
        self, observations: dict[str, object], message: str
    ) -> None:
        payload = {**_SERIES, "value": observations}

        with pytest.raises(ValueError, match=message):
            parse_series(payload, {"geo": "NL", "unit": "PC"}, "Fallback")

    def test_parse_series_uses_singleton_dimensions_and_fallback_label(self) -> None:
        result = parse_series(
            {**_SERIES, "label": None, "value": {"0": None}},
            {},
            "Fallback",
        )

        assert result.dataset_name == "Fallback"
        assert result.dimensions == {"geo": "NL", "unit": "PC"}
        assert result.values == [None, None, None]
