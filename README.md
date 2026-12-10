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

The browser-facing HTML, CSS, and JavaScript live in
`services/public-website/src/public_website/frontend/`, separate from the Python
backend files in `services/public-website/src/public_website/`. The frontend is
included in the service's Python distribution.

The JavaScript uses JSDoc type annotations; editor type checking for React and
Leaflet also requires their corresponding type definitions. The annotations do
not add a build step or runtime dependencies.

The homepage loads React from esm.sh, Leaflet from unpkg, and map tiles from
OpenStreetMap. The button and map require JavaScript and an internet connection.
No JavaScript runtime or build step is needed on the server. Review the
[OpenStreetMap tile usage policy](https://operations.osmfoundation.org/policies/tiles/)
and choose an appropriate tile provider before production deployment.

## Testing

Install the test dependencies and Chromium, then run the test suite:

```bash
uv sync --all-packages --all-groups
uv run --all-packages playwright install chromium
uv run --all-packages pytest
```

The browser tests load React and Leaflet from their configured CDNs. They are
skipped if a request encounters a network error during page loading; HTTP errors
and frontend failures still fail the tests. Map tile requests are blocked during
the tests.
