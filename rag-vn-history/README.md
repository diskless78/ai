# Vietnam History RAG

A learning project: a chatbot that answers questions about Vietnamese history, using Vietnamese Wikipedia articles as its source and citing them.

**Status:** steps 0-10 done (15 articles); results in eval/results.md, 2-article baseline in eval/results-2-articles.md. Search is hybrid with 10 chunks (eval/results-search.md). The web chat is deployed to k8s-sit at https://history-chat.sit.centralretail.com.vn. It has no login (internal testing only).

## How it works

1. **Ingest:** download articles → split into chunks → embed with `bge-m3` → store in Milvus.
2. **Ask:** embed the question → find the nearest chunks → send them to `gemma-4` → answer with sources.

Full details: [docs/flow.md](docs/flow.md). Build order: [docs/plan.md](docs/plan.md). Step details (Vietnamese): [docs/detail.md](docs/detail.md).

## Stack

| Part | Choice |
|---|---|
| Language | Python |
| Embedding model | `BAAI/bge-m3`, runs locally (about 2 GB download) |
| Vector database | Milvus 2.6 standalone on k8s-sit, namespace `group-milvus` |
| LLM | `gemma-4` through the internal AI gateway |
| Data | Vietnamese Wikipedia (CC BY-SA, keep the source link) |

## Requirements

- Python 3.10 or newer (developed with 3.13)
- `kubectl` with access to the SIT cluster
- Network access to the AI gateway and Vietnamese Wikipedia

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # then fill in the values
```

| Variable | Description |
|---|---|
| `MILVUS_URI` | `https://milvus.sit.centralretail.com.vn` |
| `MILVUS_DB` | `history_vn` |
| `MILVUS_USER` | `history_app` (not root) |
| `MILVUS_PASSWORD` | Milvus password |
| `AI_ENDPOINT` | Chat completions URL |
| `AI_MODEL` | `gemma-4` |
| `AI_API_KEY` | Gateway API key |

Never commit `.env`.

## Usage

Code talks to Milvus through its REST API over HTTPS, so no port-forward is needed.

One-time database and user setup (admin, from the repository root): `python milvus/setup_db.py`.

```bash
python -m src.download                      # fetch articles into data/raw
python -m src.ingest                        # chunk, embed, load into Milvus
python -m src.ask "Ai dời đô về Thăng Long?"
python -m eval.evaluate                     # compare embedding models
python -m streamlit run src/app.py          # web chat                     # measure quality
```

## Deploy

```bash
scripts/build_push.sh 0.2.0    # build on the build host, push to Harbor
scripts/deploy.sh              # create secrets from .env and apply deploy/chat.yaml
```

For a new version, pass a new tag and update `image` in `deploy/chat.yaml`. The Harbor robot account expires 365 days after creation.

## Browsing the data

Attu web UI: `https://milvus.sit.centralretail.com.vn` (needs a DNS record for that name, or an `/etc/hosts` entry).

## Limitations

- Answers come only from the downloaded articles, and Wikipedia can contain errors.
- Counting and cross-period comparison questions work poorly with basic RAG.
- Each question is independent; there is no chat history.
- Learning setup only: a single Milvus instance with no backup.
