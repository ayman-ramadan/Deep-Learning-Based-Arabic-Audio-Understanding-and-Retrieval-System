"""Optional FastAPI application."""

from pathlib import Path
from typing import Any

from ai_projects import __version__
from ai_projects.audio_analysis.service import AudioAnalysisService
from ai_projects.website_qa.domain import WebDocument
from ai_projects.website_qa.service import WebsiteQAService

try:
    from pydantic import BaseModel, Field
except ImportError:  # pragma: no cover - handled when create_app is called
    BaseModel = object  # type: ignore[assignment,misc]

    def Field(default: object = None, **kwargs: object) -> object:
        return default


class WebsiteQueryRequest(BaseModel):
    url: str | None = None
    title: str = "Inline document"
    html_text: str | None = Field(default=None, description="Optional text already extracted.")
    question: str
    top_k: int = 5


class AudioTranscriptRequest(BaseModel):
    transcript: str
    query: str = ""
    top_k: int = 5


def create_app() -> Any:
    """Create the FastAPI app."""

    try:
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        from fastapi.responses import RedirectResponse, Response
        from fastapi.staticfiles import StaticFiles
    except ImportError as exc:
        raise RuntimeError("Install the API extras with: pip install -e '.[api]'") from exc

    app = FastAPI(title="AI Engineering Projects", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    website_service = WebsiteQAService()
    audio_service = AudioAnalysisService()

    @app.get("/api/v1/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": __version__,
            "projects": ["website_qa", "audio_analysis"],
        }

    @app.post("/api/v1/website/query")
    def website_query(payload: WebsiteQueryRequest) -> dict[str, Any]:
        if payload.html_text:
            document = WebDocument(
                url=payload.url or "inline://document",
                title=payload.title,
                text=payload.html_text,
            )
            return website_service.answer_document(
                document,
                payload.question,
                top_k=payload.top_k,
            ).to_dict()
        if not payload.url:
            raise ValueError("Either url or html_text must be supplied.")
        return website_service.answer_from_url(
            payload.url,
            payload.question,
            top_k=payload.top_k,
        ).to_dict()

    @app.post("/api/v1/audio/process-transcript")
    def audio_process_transcript(payload: AudioTranscriptRequest) -> dict[str, Any]:
        return audio_service.process_transcript(
            payload.transcript,
            query=payload.query,
            top_k=payload.top_k,
        ).to_dict()

    web_dir = Path(__file__).resolve().parents[3] / "web"
    if web_dir.exists():
        app.mount("/ui", StaticFiles(directory=web_dir, html=True), name="ui")

        @app.get("/", include_in_schema=False)
        def index_redirect() -> RedirectResponse:
            return RedirectResponse(url="/ui/")

        @app.get("/favicon.ico", include_in_schema=False)
        def favicon() -> Response:
            return Response(status_code=204)

    return app
