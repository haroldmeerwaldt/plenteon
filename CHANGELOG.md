# Changelog

### Add an interactive homepage [(#6)](https://github.com/haroldmeerwaldt/plenteon/pull/6)
- Replaced the root JSON response with a homepage featuring a click counter and an interactive OpenStreetMap map.
- Served the frontend as static assets while retaining the health endpoint.

### Add continuous integration [(#4)](https://github.com/haroldmeerwaldt/plenteon/pull/4)
- Added CI jobs for pytest, ty, Ruff linting, and Ruff formatting.

### Set up a simple FastAPI website [(#2)](https://github.com/haroldmeerwaldt/plenteon/pull/2)
- Added the initial FastAPI public website with root and health endpoints.
- Set up the Python workspace with `uv`, including the `public-website` service and `plenteon-dev` command.
- Added project setup and run instructions.
