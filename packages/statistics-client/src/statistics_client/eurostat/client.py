from urllib.parse import quote

import httpx

from statistics_client.base import SeriesResult, StatisticsSource
from statistics_client.eurostat.parsing import parse_catalogue, parse_series

_CATALOGUE_URL = "https://ec.europa.eu/eurostat/api/dissemination/catalogue/toc/txt"
_STATISTICS_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"


class EurostatClient(StatisticsSource):
    name = "Eurostat"

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._http_client = http_client or httpx.AsyncClient()
        self._owns_http_client = http_client is None
        self._catalogue_cache: dict[str, tuple[str, str] | None] | None = None

    async def fetch_series(
        self, dataset_name: str, filters: dict[str, str]
    ) -> SeriesResult:
        if "lang" in filters:
            raise ValueError("'lang' is reserved for Eurostat's response language.")

        dataset = (await self._catalogue).get(dataset_name.casefold())
        if dataset is None:
            raise ValueError(f"Unknown or ambiguous Eurostat dataset: {dataset_name}")
        dataset_code, catalogue_name = dataset
        response = await self._http_client.get(
            f"{_STATISTICS_URL}/{quote(dataset_code, safe='')}",
            params={**filters, "lang": "en"},
        )
        response.raise_for_status()
        return parse_series(response.json(), filters, catalogue_name)

    @property
    async def _catalogue(self) -> dict[str, tuple[str, str] | None]:
        if self._catalogue_cache is None:
            response = await self._http_client.get(_CATALOGUE_URL, params={"lang": "en"})
            response.raise_for_status()
            self._catalogue_cache = parse_catalogue(response.text)
        return self._catalogue_cache

    async def aclose(self) -> None:
        if self._owns_http_client:
            await self._http_client.aclose()
