"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.dance_engine import MatchRequest, MatchResult, match_dance_styles
from backend.app.dance_styles import load_dance_styles

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load dance style data on startup."""
    app.state.dance_styles = load_dance_styles()
    yield


app = FastAPI(
    title="Dance-Finder API",
    description="Backend für die Dance-Finder PWA",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/api/dance-styles", tags=["dance"])
async def get_dance_styles() -> dict:
    """Return all known dance styles."""
    db = app.state.dance_styles
    return {"styles": [s.model_dump() for s in db.styles]}


@app.post("/api/match", tags=["dance"], response_model=MatchResult)
async def match_dance(request: MatchRequest) -> MatchResult:
    """Match BPM and time signature to dance styles with confidence scores."""
    db = app.state.dance_styles
    return match_dance_styles(
        db,
        bpm=request.bpm,
        time_signature_numerator=request.time_signature_numerator,
        time_signature_denominator=request.time_signature_denominator,
    )


if FRONTEND_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/", tags=["frontend"])
    async def serve_frontend() -> FileResponse:
        """Serve the PWA entry point."""
        return FileResponse(str(FRONTEND_DIR / "index.html"))
