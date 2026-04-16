# Architecture

## System Boundaries

The repository contains two project modules and one shared foundation:

- `website_qa`: URL ingestion, text extraction, chunking, hybrid retrieval, and
  extractive answer generation.
- `audio_analysis`: audio validation, ASR abstraction, transcript cleanup,
  summarization, and semantic search.
- `common`: normalization, chunking, retrieval, and safety helpers.

## Website QA Flow

```text
User question
  -> sanitize query
  -> fetch and extract website text
  -> Arabic-aware normalization and sentence chunking
  -> sparse retrieval + dense retrieval
  -> RRF fusion
  -> extractive answer selection
  -> answer, confidence, source snippets
```

Production replacements:

- Replace `WebsiteScraper` with Trafilatura plus Playwright for JS-heavy pages.
- Enable SentenceTransformers embeddings with `AI_PROJECTS_EMBEDDING_BACKEND=sentence-transformers`.
- Recommended Arabic/multilingual model: `intfloat/multilingual-e5-base`.
- Replace in-memory search with FAISS, Qdrant, or Elasticsearch.
- Replace `ExtractiveAnswerer` with RoBERTa QA or a RAG generator.

## Arabic Retrieval Preprocessing

Arabic text is indexed with a retrieval-specific normalization path:

- remove diacritics and tatweel
- normalize alef forms, hamza forms, ya/alef-maqsura, and taa marbuta
- remove frequent Arabic stopwords
- apply light prefix/suffix stemming for forms such as `والرياضة`
- split chunks on Arabic and English sentence punctuation

The original text is preserved for user-visible answers and source snippets.

## Audio Analysis Flow

```text
Audio file or transcript
  -> validate input
  -> ASR provider
  -> transcript cleanup
  -> extractive or abstractive summary
  -> transcript chunking
  -> hybrid search
  -> ranked text hits with timestamps
```

Production replacements:

- Replace `TranscriptSidecarASRProvider` with `faster-whisper`.
- Add FFmpeg conversion to 16 kHz mono WAV.
- Add Silero VAD or pyannote diarization before ASR.
- Replace `ExtractiveSummarizer` with araT5v2 or AraBART.
- Persist vectors in Qdrant with metadata filters.

## Engineering Principles

- Dependency inversion: services depend on provider interfaces.
- Separation of concerns: API, orchestration, retrieval, and domain models are separate.
- Testability: core flows run without model downloads or network setup.
- Observability-ready: result objects expose confidence, warnings, sources, and metadata.
- Replaceability: fallback components are intentionally small and swappable.
