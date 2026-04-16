# Deployment Guide

## Local Development

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
python -m ai_projects.cli health
```

## API Runtime

```powershell
pip install -e ".[api]"
uvicorn ai_projects.api.main:create_app --factory --host 0.0.0.0 --port 8000
```

## Production Services

Recommended production topology:

- API: FastAPI + Uvicorn workers
- Background jobs: Celery + Redis
- Website store: PostgreSQL or MongoDB
- Vector database: Qdrant or FAISS service
- Object storage: MinIO or S3 for audio files
- Monitoring: Prometheus + Grafana

## Environment Variables

```text
AI_PROJECTS_ENV=production
AI_PROJECTS_VECTOR_BACKEND=qdrant
AI_PROJECTS_QDRANT_URL=http://qdrant:6333
AI_PROJECTS_REDIS_URL=redis://redis:6379/0
AI_PROJECTS_MODEL_DEVICE=cuda
```

Arabic semantic retrieval:

```text
AI_PROJECTS_EMBEDDING_BACKEND=sentence-transformers
AI_PROJECTS_EMBEDDING_MODEL=intfloat/multilingual-e5-base
```

Install the ML extras before enabling that backend:

```powershell
pip install -e ".[ml]"
```

## Scaling Notes

- Put long website indexing and audio processing jobs behind a task queue.
- Use separate GPU workers for ASR and summarization.
- Cache query embeddings and frequent QA responses.
- Set request limits for URL crawling and uploaded audio duration.
