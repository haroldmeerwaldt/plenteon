# Repository guidance

## Project structure
- This repository is a Python workspace managed with `uv`; the root project and service packages require Python 3.15 or newer.
- Keep the public website service in `services/public-website/` and its Python source under `src/public_website/`.
- The FastAPI application is `public_website.main:app`. Run it from the workspace root with `uv run uvicorn public_website.main:app --reload`.

## Testing
- Use pytest for tests. Keep unit tests in a `tests/` directory within the relevant service or package, with the test directory and file structure mirroring the service or package source structure.
- Group related tests in test classes where practical; a module is acceptable for tests that do not benefit from a class.
- Define fixtures inside test classes and use fixtures instead of factory methods. Use parametrization when it fits.
- Use the pytest-mock `mocker` fixture instead of the `unittest.mock` module or pytest's `monkeypatch` fixture.
- Keep the number of tests focused: cover happy paths, sensible input variations, and applicable exceptions or warnings.
- Order test classes to match the classes under test. Within each class, order test methods to match the methods under test; group each method's happy-path, exception, and warning tests together, in that order.

## Dependencies and style
- Update dependency declarations in the relevant `pyproject.toml` and keep `uv.lock` in sync through `uv`.
- Follow existing Python style: four-space indentation, type annotations, and focused changes.
- Prefer `provided_value or default_value` when using a default for an optional value.
- For values initialized lazily, prefer a property that performs the one-time initialization on first access.

## Changelog and merge requests
- Include a changelog entry for each merge request, but only when requested, not at each modification of the code; focus on user-facing functionality when applicable and otherwise a concise summary.
- Summarize the complete set of changes relative to `main` in merge request summaries, as a separate Markdown code block for easy copying.
