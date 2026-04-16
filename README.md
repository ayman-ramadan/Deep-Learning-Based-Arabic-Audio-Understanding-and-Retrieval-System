# AI Engineering Projects

This repository implements two AI systems from the project brief as a single,
well-structured Python codebase:

1. Website Question Answering System
2. Intelligent Audio Analysis System

The implementation is modular by design. The default runtime uses lightweight
standard-library fallbacks so the project can run in restricted environments.
Production adapters for FastAPI, Whisper, Transformers, FAISS, Qdrant, Redis,
and diarization can be added behind the same service interfaces.

## Architecture

```text
src/ai_projects/
  api/                 Optional FastAPI boundary
  audio_analysis/      ASR, transcript summarization, audio semantic search
  common/              Shared chunking, retrieval, vector index utilities
  website_qa/          Crawling, preprocessing, retrieval, QA service
  cli.py               Command-line entry point
```

The core design follows clean architecture principles:

- domain objects are plain dataclasses
- services orchestrate workflows
- adapters isolate I/O and model integrations
- tests target behavior rather than framework details
- heavy AI components are replaceable behind protocols/classes

## Quick Start

```powershell
$env:PYTHONPATH="src"
python -m ai_projects.cli health
python -m unittest discover -s tests
```

## Website QA Example

```powershell
$env:PYTHONPATH="src"
python -m ai_projects.cli website-ask --url https://gate.ahram.org.eg/ --question "ما أبرز الأخبار أو الأقسام في بوابة الأهرام؟"
```

For stronger Arabic retrieval, enable a multilingual sentence embedding model:

```powershell
pip install -e ".[ml]"
$env:AI_PROJECTS_EMBEDDING_BACKEND="sentence-transformers"
$env:AI_PROJECTS_EMBEDDING_MODEL="intfloat/multilingual-e5-base"
$env:PYTHONPATH="src"
python -m ai_projects.cli website-ask --url https://gate.ahram.org.eg/ --question "ما أبرز الأخبار أو الأقسام في بوابة الأهرام؟"
```

The default fallback still works offline. The model backend gives better semantic
matching for Arabic questions, paraphrases, and noisy website chunks.

## Audio Analysis Example

The lightweight ASR provider expects a `.txt` transcript sidecar next to the
audio file. This keeps the workflow testable without downloading speech models.

```powershell
$env:PYTHONPATH="src"
python -m ai_projects.cli audio-process --audio meeting.wav --query "deadline"
```

You can also process raw transcript text directly:

```powershell
$env:PYTHONPATH="src"
python -m ai_projects.cli audio-transcript --transcript "Meeting notes..." --query "deadline"
```

The web UI also supports recording from your computer microphone in the Audio
Analysis workspace. Click `Start Recording`, allow microphone access, speak, then
click `Stop`. The recording is previewed in the browser and can be downloaded.
When supported by the browser, live speech recognition fills the transcript box;
otherwise paste or edit the transcript before running semantic search.

## Optional API

```powershell
pip install -e ".[api]"
uvicorn ai_projects.api.main:create_app --factory --reload
```

Open the professional web UI:

```text
http://127.0.0.1:8000/ui/
```

Endpoints:

- `GET /api/v1/health`
- `POST /api/v1/website/query`
- `POST /api/v1/audio/process-transcript`

## Static UI

The UI can also be opened directly from:

```text
web/index.html
```

Direct browser mode includes local demo fallbacks. Start the FastAPI server when
you want the Website QA workspace to crawl live URLs through the backend.

## Documentation

- [Architecture](docs/architecture.md)
- [Deployment Guide](docs/deployment.md)
- [Dataset Cards](docs/dataset_cards.md)
- [Experiment Plan](docs/experiments.md)
