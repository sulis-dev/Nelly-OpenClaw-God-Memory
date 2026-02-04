#!/usr/bin/env python3
import argparse, json, glob, uuid, urllib.request, time, os

OPENAI_URL = "https://api.openai.com/v1/embeddings"
MODEL = "text-embedding-3-small"


def load_key(config_path):
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return cfg["models"]["providers"]["openai"]["apiKey"]


def embed(text, key, retries=5):
    payload = {"model": MODEL, "input": text}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(OPENAI_URL, data=json.dumps(payload).encode("utf-8"), headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            })
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            return data["data"][0]["embedding"]
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1)


def chroma_add(chroma_url, collection_id, ids, docs, metas, embeds):
    payload = json.dumps({
        "ids": ids,
        "documents": docs,
        "metadatas": metas,
        "embeddings": embeds,
    }).encode("utf-8")
    req = urllib.request.Request(chroma_url + f"/api/v2/tenants/default_tenant/databases/default_database/collections/{collection_id}/add",
                                 data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection-id", required=True)
    ap.add_argument("--chroma-url", default="http://localhost:8100")
    ap.add_argument("--config", default=os.path.expanduser("~/.openclaw/openclaw.json"))
    ap.add_argument("--workspace", default=os.path.expanduser("~/.openclaw/workspace"))
    args = ap.parse_args()

    key = load_key(args.config)
    files = [os.path.join(args.workspace, "MEMORY.md")] + sorted(glob.glob(os.path.join(args.workspace, "memory", "*.md")))

    chunk_size = 800
    batch_ids, batch_docs, batch_metas, batch_embeds = [], [], [], []
    count_chunks = 0

    for path in files:
        if not os.path.exists(path):
            continue
        text = open(path, "r", encoding="utf-8").read().strip()
        if not text:
            continue
        chunks, current = [], ""
        for para in text.split("\n\n"):
            if len(current) + len(para) + 2 <= chunk_size:
                current = (current + "\n\n" + para).strip()
            else:
                if current:
                    chunks.append(current)
                current = para
        if current:
            chunks.append(current)

        for i, chunk in enumerate(chunks):
            uid = str(uuid.uuid4())
            meta = {"source": path, "chunk": i, "model": MODEL}
            emb = embed(chunk, key)
            batch_ids.append(uid)
            batch_docs.append(chunk)
            batch_metas.append(meta)
            batch_embeds.append(emb)
            count_chunks += 1
            if len(batch_ids) >= 20:
                chroma_add(args.chroma_url, args.collection_id, batch_ids, batch_docs, batch_metas, batch_embeds)
                batch_ids, batch_docs, batch_metas, batch_embeds = [], [], [], []

    if batch_ids:
        chroma_add(args.chroma_url, args.collection_id, batch_ids, batch_docs, batch_metas, batch_embeds)

    print(f"seeded_chunks={count_chunks}")


if __name__ == "__main__":
    main()
