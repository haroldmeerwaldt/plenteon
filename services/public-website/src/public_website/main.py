from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Plenteon")
_frontend_dir = Path(__file__).parent / "frontend"
app.mount("/static", StaticFiles(directory=_frontend_dir), name="static")


@app.get("/")
def read_root() -> FileResponse:
    return FileResponse(_frontend_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
