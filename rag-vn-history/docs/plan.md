# Implementation plan

Build one step at a time. Each step ends with something you can run and check before moving on.

| Step | Goal | Files | Done when |
|---|---|---|---|
| 0 | Skeleton | `requirements.txt`, `.env.example`, `.gitignore`, `src/config.py`, `deploy/` | Dependencies install, config loads, `git status` does not show `.env` |
| 1 | Download | `data/sources.yaml`, `src/download.py` | Lý and Trần articles are in `data/raw/` with metadata |
| 2 | Chunk | `src/chunking.py` | Printed chunks read well and have a title/section prefix |
| 3 | Embed and store | `src/embedding.py`, `src/vector_store.py`, `src/ingest.py` | Chunks are visible in Attu; running twice creates no duplicates |
| 4 | Retrieve | `src/ask.py` (search only) | For 5 test questions, the right chunk is in the top 5 |
| 5 | Answer | `src/llm.py`, `src/ask.py` | Answers cite sources; out-of-scope questions are refused |
| 6 | Evaluate | `eval/questions.csv`, `eval/evaluate.py` | A baseline score for 20-30 questions is recorded |
| 7 | Full data | `data/sources.yaml` | All periods ingested and the evaluation run again |
| 8 | Web chat | `src/app.py` (Streamlit) | Chat with sources works on your machine |
| 9 | Container image | `Dockerfile`, `.dockerignore` | Image is pushed to the internal registry |
| 10 | Deploy | `deploy/chat.yaml` | The chat opens at its domain and asks for a password |

## Step notes

**0. Skeleton**
- Dependencies: `sentence-transformers`, `requests`, `python-dotenv`, `pyyaml`.
- `deploy/` holds only the chat app manifests. Milvus deployment files live in `../milvus/`.
- Copy the Milvus password from `milvus/.env` and the gateway settings from `document/info.md` into `.env`.
- Ignore `.env`, `.venv/` and `data/raw/`.

**1. Download**
- Send a generic User-Agent with no personal details.
- Convert rendered HTML to text (`src/html_to_text.py`); the plain-text API drops tables.

**2. Chunk**
- Start at 300-500 tokens with 50 overlap, counted with the `bge-m3` tokenizer.
- Drop reference sections and "Thế phả" (family trees turn into noise as text). Never split a table row.

**5. Answer**
- Check first that the gateway accepts a simple request with model `qwen4`.

## Web chat deployment (steps 8-10)

| Item | Choice |
|---|---|
| UI | Streamlit |
| Namespace | `group-milvus` |
| Kubernetes objects | Deployment (1 replica), Service (port 8501), Ingress (class `kong`), Secret, no PVC: the model is inside the image |
| Domain | `history-chat.sit.centralretail.com.vn` |
| DNS record | CNAME to `platform-sit.pdc.crv.local` |
| Milvus address | `http://milvus.group-milvus.svc.platform-sit.crv.local:19530` |
| Milvus user | A read-only user for the chat pod |
| Login | Password checked by the app, stored in the Secret; use HTTPS |
| Memory | Request about 4 GiB, because `bge-m3` runs inside the pod (CPU) |

Image (step 9):
- Build host: `ssh adm-thanhdc@10.250.80.10`.
- Name: `harbor.centralretail.com.vn/marcus.duong/historical-chatbot`, tagged by version (not only `latest`).
- Build for `linux/amd64`, because the cluster nodes are amd64.
- `scripts/build_push.sh` reads the registry user and password from `.env` and uses `docker login --password-stdin`.
- The script removes only the images it built; no global `docker prune`.
- If the Harbor project is private, add an image pull secret to `group-milvus`.

Check before step 9:
- Whether pods can reach the AI gateway.
- Where pods can get `bge-m3` from (Hugging Face may be blocked).

## Articles (step 7)

| Period | Vietnamese Wikipedia articles |
|---|---|
| Founding and Chinese rule | Hồng Bàng, Bắc thuộc |
| Early independence | Nhà Ngô, Nhà Đinh, Nhà Tiền Lê |
| Dynastic era | Nhà Lý, Nhà Trần, Nhà Hồ, Nhà Hậu Lê, Nhà Tây Sơn, Nhà Nguyễn |
| French colonial | Pháp thuộc |
| Modern | Chiến tranh Đông Dương, Chiến tranh Việt Nam, Đổi Mới |

## Risks

| Risk | Handling |
|---|---|
| `bge-m3` is slow without a GPU | Start with 2 articles; batch the embedding |
| Gateway behaves differently from the OpenAI format | Test it at the start of step 5 |
| Connection drops during ingest | Ingest is safe to run again |
| Very long articles dominate search results | Check in step 6; limit chunks per article if needed |

## Later, only if the evaluation shows a need

Reranker, hybrid keyword + vector search, chat history.
