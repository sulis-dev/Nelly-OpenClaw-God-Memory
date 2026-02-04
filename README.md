![Nelly](./elephant-reference-2026-02-04.jpg)

# Nelly‑OpenClaw‑God‑Memory 🧠🐘

A **God‑tier memory stack** for OpenClaw. Built for **speed, reliability, and deep recall** without slowing normal chat.

## Why this system is so good

- **Two‑layer memory**: durable disk storage (ChromaDB) + fast semantic recall (embeddings)
- **Low‑latency**: only injects memories when relevant (thresholded auto‑recall)
- **No hallucinations**: if a reliable answer isn’t found, it explicitly says so
- **Resilient**: rolling + session‑guard summaries prevent short sessions from being lost
- **Shareable**: packaged as a skill so other OpenClaw systems can adopt it quickly

## Architecture (high level)

**1) ChromaDB (local)**
- Stores semantic memory vectors on disk
- Provides fast similarity search

**2) OpenAI Embeddings (via local proxy)**
- Stable, high‑quality embeddings for retrieval
- Proxy keeps OpenClaw config simple and avoids changing plugin code

**3) Auto‑recall + Session Capture**
- Auto‑recall injects relevant memories only when needed
- Rolling summaries + session‑guard ensure short sessions aren’t lost

## What it stores

- **Daily summaries** → `memory/YYYY‑MM‑DD.md`
- **Long‑term facts** → `MEMORY.md`
- **Vectorized memory** → ChromaDB collection

## Why it won’t slow users down

- Auto‑recall is **thresholded** (minScore) and **limited** (top‑3)
- Short prompts skip recall
- New topics pass through fast with no memory injection

---

# Quick Start (for other OpenClaw systems)

1) **Start ChromaDB**
```bash
docker run -d --name chromadb -p 8100:8000 chromadb/chroma:latest
```

2) **Install the embeddings proxy**
```bash
sudo cp scripts/openai-embeddings-proxy.py /opt/openclaw/
sudo cp scripts/openai-embeddings-proxy.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now openai-embeddings-proxy
```

3) **Create the Chroma collection**
```bash
curl -s -X POST http://localhost:8100/api/v2/tenants/default_tenant/databases/default_database/collections \
  -H 'Content-Type: application/json' \
  -d '{"name":"openclaw-memory-openai"}'
```

4) **Enable the plugin** (edit OpenClaw config)
```json
"plugins": {
  "entries": {
    "chromadb-memory": {
      "enabled": true,
      "config": {
        "chromaUrl": "http://localhost:8100",
        "collectionId": "<collection-id>",
        "ollamaUrl": "http://127.0.0.1:8111",
        "embeddingModel": "text-embedding-3-small",
        "autoRecall": true,
        "autoRecallResults": 3,
        "minScore": 0.5
      }
    }
  }
}
```

5) **Seed memory**
```bash
python3 scripts/seed_memory_openai.py --collection-id <collection-id>
```

---

## OpenAI Key

This system requires an OpenAI key **only for embeddings**. Chat model can remain local.

- Store key in OpenClaw config (`models.providers.openai.apiKey`)
- Do **not** hardcode keys in scripts

---

## What each database does

- **ChromaDB**: stores your long‑term memory vectors
- **MEMORY.md / memory/*.md**: human‑readable facts + daily logs
- **(Optional) Memgraph**: for structured relationship graphs (not required)

---

## License
MIT
