# Plenteon
Plenteon is a website for visualization, simulation, and serious gaming with public datasets

## Installation

### Windows
```bash
winget install --id=astral-sh.uv -e
uv sync
```

## Execution
```bash
uv run plenteon-dev
```

Open `http://localhost:8000/` to view the homepage. The health endpoint remains
available at `http://localhost:8000/health`.

## Testing

Install the test dependencies and Chromium, then run the test suite:

```bash
uv sync --all-packages --all-groups
uv run --all-packages playwright install chromium
uv run --all-packages pytest
```

The browser tests load React and Leaflet from their configured CDNs. 
