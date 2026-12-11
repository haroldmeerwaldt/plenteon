import csv
from io import StringIO
from math import prod
from typing import TypeGuard

from statistics_client.base import SeriesResult


def _is_string_list(value: object) -> TypeGuard[list[str]]:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def parse_catalogue(contents: str) -> dict[str, tuple[str, str] | None]:
    """Parse Eurostat's tab-separated catalogue into case-insensitive code/title keys."""
    catalogue: dict[str, tuple[str, str] | None] = {}
    for row in csv.DictReader(StringIO(contents), delimiter="\t"):
        if row.get("type") not in {"dataset", "table"}:
            continue
        code = (row.get("code") or "").strip()
        title = (row.get("title") or "").strip()
        if not code or not title:
            continue
        dataset = (code, title)
        for key in {code.casefold(), title.casefold()}:
            if key not in catalogue:
                catalogue[key] = dataset
            elif catalogue[key] != dataset:
                catalogue[key] = None
    return catalogue


def parse_series(
    payload: object, filters: dict[str, str], fallback_name: str
) -> SeriesResult:
    """Parse a Eurostat JSON-stat response into one time series."""
    if not isinstance(payload, dict):
        raise TypeError("Eurostat returned an invalid JSON-stat response.")

    identifiers = payload.get("id")
    sizes = payload.get("size")
    dimensions = payload.get("dimension")
    observations = payload.get("value", {})
    if (
        not _is_string_list(identifiers)
        or not isinstance(sizes, list)
        or len(identifiers) != len(sizes)
        or not isinstance(dimensions, dict)
        or not isinstance(observations, dict)
        or "time" not in identifiers
    ):
        raise ValueError("Eurostat returned an incomplete JSON-stat response.")
    if any(not isinstance(size, int) or size < 1 for size in sizes):
        raise ValueError("Eurostat returned invalid dimension sizes.")
    if any(key not in identifiers for key in filters):
        raise ValueError("A filter does not match a Eurostat dimension.")

    category_indices: dict[str, dict[str, int]] = {}
    for identifier in identifiers:
        dimension = dimensions.get(identifier)
        category = dimension.get("category") if isinstance(dimension, dict) else None
        indices = category.get("index") if isinstance(category, dict) else None
        if not isinstance(indices, dict) or any(
            not isinstance(position, int) for position in indices.values()
        ):
            raise ValueError(f"Eurostat returned invalid categories for {identifier}.")
        category_indices[identifier] = indices

    if any(len(category_indices[key]) != size for key, size in zip(identifiers, sizes)):
        raise ValueError("Eurostat returned inconsistent category sizes.")
    if any(
        set(category_indices[identifier].values()) != set(range(size))
        for identifier, size in zip(identifiers, sizes)
    ):
        raise ValueError("Eurostat returned invalid category positions.")

    time_index = identifiers.index("time")
    periods_by_index = {
        position: period for period, position in category_indices["time"].items()
    }
    periods = [period for _, period in sorted(periods_by_index.items())]
    period_offsets = {
        position: offset for offset, position in enumerate(sorted(periods_by_index))
    }

    selected_indices: dict[str, int] = {}
    selected_dimensions: dict[str, str] = {}
    for identifier in identifiers:
        if identifier == "time":
            continue
        categories = category_indices[identifier]
        selected = filters.get(identifier)
        if selected is not None:
            if selected not in categories:
                raise ValueError(f"Unknown value {selected!r} for dimension {identifier}.")
            selected_indices[identifier] = categories[selected]
            selected_dimensions[identifier] = selected
        elif len(categories) == 1:
            selected_dimensions[identifier] = next(iter(categories))
            selected_indices[identifier] = next(iter(categories.values()))
        else:
            raise ValueError(f"Filter dimension {identifier!r} to select one series.")

    values: list[float | None] = [None] * len(periods)
    total_observations = prod(sizes)
    for key, value in observations.items():
        if not isinstance(key, str) or not key.isdecimal():
            raise ValueError("Eurostat returned an invalid observation index.")
        flat_index = int(key)
        if flat_index >= total_observations:
            raise ValueError("Eurostat returned an out-of-range observation index.")
        coordinates = [0] * len(sizes)
        remainder = flat_index
        for index in range(len(sizes) - 1, -1, -1):
            coordinates[index] = remainder % sizes[index]
            remainder //= sizes[index]
        if any(
            coordinates[index] != selected_indices[identifier]
            for index, identifier in enumerate(identifiers)
            if identifier != "time"
        ):
            continue
        observation = value
        if observation is not None and (
            not isinstance(observation, int | float) or isinstance(observation, bool)
        ):
            raise ValueError("Eurostat returned a non-numeric observation.")
        period_offset = period_offsets[coordinates[time_index]]
        values[period_offset] = float(observation) if observation is not None else None

    label = payload.get("label")
    return SeriesResult(
        dataset_name=label if isinstance(label, str) else fallback_name,
        dimensions=selected_dimensions,
        period=periods,
        values=values,
    )
