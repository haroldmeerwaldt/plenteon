def serve_dev() -> None:  # pragma: no cover
    """Dev entrypoint: serve the public website with autoreload."""
    import uvicorn

    uvicorn.run("public_website.main:app", reload=True)
