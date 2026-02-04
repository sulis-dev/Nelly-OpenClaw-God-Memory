---
name: nelly-openclaw-god-memory
description: "Set up the Nelly OpenClaw God Memory stack (ChromaDB + OpenAI embeddings proxy + auto-recall + session journaling). Use when a user wants a robust, low-latency RAG memory system with local storage and OpenAI embeddings."
---

# Nelly OpenClaw God Memory (Skill)

Use this skill to install and wire the **God Memory** stack for OpenClaw. The goal: **fast, reliable, low‑latency memory recall** with durable storage.

## What this sets up

- **ChromaDB** (local vector DB via Docker)
- **OpenAI embeddings proxy** (local HTTP shim for embeddings)
- **chromadb-memory plugin** (auto‑recall + manual search)
- **Session capture** (scheduled summaries to `memory/YYYY‑MM‑DD.md` + `MEMORY.md`)

## Safety & Privacy

- Do **not** store keys in files. Ask the user for their OpenAI API key and set it in OpenClaw config.
- Keep embeddings local‑first with ChromaDB; only the embedding call uses OpenAI.

## Setup Steps (high‑level)

1. **Start ChromaDB** (Docker):
   ```bash
   docker run -d --name chromadb -p 8100:8000 chromadb/chroma:latest
   ```

2. **Install the embeddings proxy** (local HTTP shim):
   - Copy `scripts/openai-embeddings-proxy.py` to the user’s workspace.
   - Create a systemd service using `scripts/openai-embeddings-proxy.service`.

3. **Create a ChromaDB collection**
   - Create `openclaw-memory-openai` and capture its collection ID.

4. **Patch OpenClaw config**
   - Enable `chromadb-memory` plugin with:
     - `chromaUrl: http://localhost:8100`
     - `collectionId: <new id>`
     - `ollamaUrl: http://127.0.0.1:8111`
     - `embeddingModel: text-embedding-3-small`
     - `autoRecall: true`

5. **Seed memory**
   - Embed `MEMORY.md` + `memory/*.md` and add to the collection.

6. **Session capture**
   - Add cron jobs:
     - Session guard summary (20 min)
     - Rolling summaries (20 min)
     - Hourly maintenance

## Scripts

- `scripts/openai-embeddings-proxy.py` – proxy server (OpenAI embeddings).
- `scripts/openai-embeddings-proxy.service` – systemd unit.
- `scripts/seed_memory_openai.py` – seed memory from local files.

## References

See `references/SETUP_GUIDE.md` for detailed install, verification, and troubleshooting.
