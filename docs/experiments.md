# Experiment Plan

## Website QA Experiments

| Experiment | Variable | Metric |
| --- | --- | --- |
| Chunk size | 128, 256, 384 tokens | Exact Match, F1, MRR |
| Retrieval mode | sparse, dense, hybrid | Recall@5, MRR |
| Answerer | extractive, generative RAG | faithfulness, latency |
| Boilerplate removal | parser, Trafilatura | retrieval noise, answer F1 |

## Audio Analysis Experiments

| Experiment | Variable | Metric |
| --- | --- | --- |
| ASR model | Whisper medium, large-v3, Arabic fine-tuned | WER, CER |
| VAD | disabled, Silero, pyannote | WER, latency |
| Summary model | extractive, araT5v2, AraBART | ROUGE, BERTScore |
| Search embedding | multilingual mpnet, Arabic-specific | Precision@5, MRR |

## Error Analysis Checklist

- Empty or boilerplate-heavy website chunks.
- Ambiguous questions with weak retrieval scores.
- Dialectal Arabic segments with low ASR confidence.
- Hallucinated summary claims not supported by transcript.
- Search results that are semantically close but timestamp-poor.

