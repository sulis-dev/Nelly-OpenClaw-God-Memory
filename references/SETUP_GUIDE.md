# Nelly OpenClaw God Memory — Setup Guide

## 1) Prereqs

- OpenClaw installed and running
- Docker installed
- OpenAI API key (for embeddings only)

## 2) Start ChromaDB

```bash
docker run -d --name chromadb -p 8100:8000 chromadb/chroma:latest
```

## 3) Install the embeddings proxy

```bash
sudo mkdir -p /opt/openclaw
sudo cp scripts/openai-embeddings-proxy.py /opt/openclaw/
sudo chmod +x /opt/openclaw/openai-embeddings-proxy.py
sudo cp scripts/openai-embeddings-proxy.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now openai-embeddings-proxy
```

## 4) Create Chroma collection

```bash
curl -s -X POST http://localhost:8100/api/v2/tenants/default_tenant/databases/default_database/collections \
  -H 'Content-Type: application/json' \
  -d '{"name":"openclaw-memory-openai"}'
```

Copy the returned `id`.

## 5) Patch OpenClaw config

Set plugin config:

```json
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
```

## 6) Seed memory

```bash
python3 scripts/seed_memory_openai.py --collection-id <collection-id>
```

## 7) Verify

- Ask a known question: “Who is the Registered Care Manager?”
- Confirm it returns a **specific answer** rather than headings.

## 8) Session capture

Set up cron tasks (examples):
- Session guard: every 20 minutes
- Rolling summary: every 20 minutes
- Hourly memory maintenance

---

## Troubleshooting

- **No recall**: verify proxy running on `127.0.0.1:8111`
- **Chroma errors**: ensure docker container is running
- **No embeddings**: check OpenAI key in OpenClaw config
