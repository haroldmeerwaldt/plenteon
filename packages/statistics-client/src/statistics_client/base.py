from typing import Protocol

from pydantic import BaseModel


class SeriesResult(BaseModel):
    dataset_name: str
    dimensions: dict[str, str]
    period: list[str]
    values: list[float | None]


class StatisticsSource(Protocol):
    name: str

    async def fetch_series(self, dataset_name: str, filters: dict[str, str]) -> SeriesResult: ...
