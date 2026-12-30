# Vietnam History RAG: end-to-end flow

## 0. Core idea

The LLM does not read the whole knowledge base on every question. We find the few most relevant passages and give only those to the LLM.

RAG has two independent flows:

| Flow | When it runs | What it does |
|---|---|---|
| **A. Ingest** | When documents are added or changed | Download → chunk → embed → store in Milvus |
| **B. Ask** | On every question | Embed question → search → build prompt → LLM |

```mermaid
flowchart LR
    subgraph A[A. Ingest]
        W[Wikipedia API] --> R[data/raw] --> C[Chunking] --> E1[bge-m3]
    end
    E1 --> M[(Milvus)]
    subgraph B[B. Ask]
        Q[Question] --> E2[bge-m3] --> S[Top 5 search] --> P[Build prompt] --> L[gemma-4] --> T[Answer + sources]
    end
    E2 -.same model.- E1
    M --> S
```

The source documents are Vietnamese Wikipedia articles, so the stored text stays in Vietnamese. `bge-m3` is multilingual.

## 1. Components

| Component | Role | Runs on |
|---|---|---|
| `bge-m3` | Turns text into a vector of 1024 numbers | Your machine |
| Milvus | Stores vectors and finds the nearest ones | k8s-sit, namespace `group-milvus` |
| `gemma-4` | Writes the answer | Internal AI gateway |
| Attu | Browses the data in Milvus | `https://milvus.sit.centralretail.com.vn` |

**What is a vector:** a list of numbers that represents the meaning of a text. Texts with similar meaning have vectors close to each other, so a question can match a passage that uses different words.

---

## Flow A: Ingest

### A1. Download articles
- Call the Vietnamese Wikipedia API for plain text, keeping section headings (`== Heading ==`).
- Save one file per article in `data/raw/`, with title, period, URL and download date.
- The list of articles and periods lives in `data/sources.yaml`.

Keeping the raw files lets you re-chunk without downloading again.

### A2. Clean
Drop sections with no real content: "Tham khảo" (References), "Chú thích" (Notes), "Liên kết ngoài" (External links), "Xem thêm" (See also). Otherwise they show up in search results.

### A3. Chunk
1. Split by section heading first.
2. Split long sections by paragraph, about 300-500 tokens per chunk.
3. Overlap neighbouring chunks by about 50 tokens so ideas are not cut in half.
4. Prefix each chunk with the article title and section name.

Step 4 matters. A chunk saying "He moved the capital..." does not say who "he" is. With `Nhà Lý > Thành lập` at the top, search is more accurate.

The numbers in steps 2 and 3 are starting points, to be tuned after measuring.

### A4. Embed
Pass each chunk through `bge-m3` to get a 1024-number vector, with normalization on.

### A5. Store in Milvus
Database `history_vn`, collection `vn_history_hybrid`. The application user `history_app` has rights in this database only.

Collection fields:

| Field | Type | Meaning |
|---|---|---|
| `id` | VARCHAR, primary key | e.g. `ly_dynasty-003` |
| `vector` | FLOAT_VECTOR(1024) | chunk vector |
| `text` | VARCHAR(8192) | chunk content |
| `title` | VARCHAR | article title |
| `section` | VARCHAR | section name |
| `period` | VARCHAR | period slug, used for filtering |
| `sort_order` | INT64 | chronological order |
| `url` | VARCHAR | source link |

Index: `HNSW`, metric `COSINE`.

Milvus measures `VARCHAR` length in bytes, and accented Vietnamese characters take 2-3 bytes, so size it generously.

**Re-ingesting an article:** delete all its old chunks (by `title`) before inserting, so no stale chunks remain.

---

## Flow B: Ask

```mermaid
sequenceDiagram
    actor U as You
    participant App as ask.py
    participant E as bge-m3
    participant M as Milvus
    participant L as gemma-4
    U->>App: "Ai dời đô về Thăng Long?"
    App->>E: question
    E-->>App: 1024-number vector
    App->>M: search(vector, limit=5, filter)
    M-->>App: 5 chunks + scores
    App->>App: drop low scores, build prompt
    App->>L: rules + chunks + question
    L-->>App: answer with [n] citations
    App-->>U: answer + source links
```

### B1. Embed the question
Use **the same model** as in A4. Vectors from different models cannot be compared.

### B2. Search Milvus
Milvus compares the question vector with the stored vectors and returns the 5 nearest chunks. The HNSW index avoids comparing against every chunk.

```python
hits = vector_store.call(
    "entities/search",
    data=[question_vector],
    annsField="vector",
    limit=5,
    filter='period == "ly_dynasty"',   # optional
    outputFields=["text", "title", "section", "url"],
)
```

A higher COSINE score means closer in meaning.

**Current setting: hybrid search, 10 chunks.** Vector search (meaning) and BM25 search (exact words, such as proper names) each return 20 chunks, and Reciprocal Rank Fusion merges them. The collection has an extra `sparse` field that Milvus fills from `text`. See `eval/results-search.md`.

### B3. Filter results
- Drop chunks with very low scores.
- If none remain, answer "not found" without calling the LLM.

There is no standard score threshold. Try questions inside and outside the scope, then pick one.

### B4. Build the prompt

```text
[system]
You answer questions about Vietnamese history.
Use only the information in DOCUMENTS.
After each statement, cite the chunk number, e.g. [1].
If the documents do not contain the answer, say you could not find it.
Answer in the same language as the question.

[user]
DOCUMENTS:
[1] (Nhà Lý > Thành lập) ...
[2] (Lịch sử Việt Nam > Nhà Lý) ...

QUESTION: Ai dời đô về Thăng Long?
```

### B5. Call the LLM
`POST` to the gateway's `/v1/chat/completions` with model `gemma-4`. Use a low `temperature` (about 0.1) to reduce made-up answers.

### B6. Return the result
Print the answer with a list of `[n] → article, section, URL` so you can check it.

---

## 2. Project structure

```
rag-vn-history/
├── README.md
├── requirements.txt
├── .env                  # keys and passwords (never commit)
├── .env.example
├── .gitignore
├── docs/
│   └── flow.md           # this document
├── data/
│   ├── sources.yaml      # article list + period
│   └── raw/              # downloaded articles
├── src/
│   ├── config.py         # reads .env
│   ├── download.py       # A1
│   ├── chunking.py       # A2, A3
│   ├── embedding.py      # A4, B1
│   ├── vector_store.py   # A5, B2
│   ├── llm.py            # B4, B5
│   ├── ingest.py         # runs flow A
│   ├── ask.py            # runs flow B
│   └── app.py            # web chat (Streamlit)
├── eval/
│   ├── questions.csv     # question + expected article/section
│   └── evaluate.py
├── Dockerfile
├── scripts/
│   └── build_push.sh
└── deploy/
    └── chat.yaml       # chat app only; Milvus files are in ../milvus
```

Variables in `.env`:

```bash
MILVUS_URI=https://milvus.sit.centralretail.com.vn
MILVUS_DB=history_vn
MILVUS_USER=history_app
MILVUS_PASSWORD=
AI_ENDPOINT=
AI_MODEL=gemma-4
AI_API_KEY=
```

Python code calls the Milvus REST API (`/v2/vectordb/...`) over the ingress, so no port-forward is needed.

---

## 3. Measuring quality

Write 20-30 questions in `eval/questions.csv`, each with the article or section that holds the answer.

| Measure | How to check | If weak, adjust |
|---|---|---|
| Retrieval | Is the right chunk in the top 5 | Chunking, then a reranker or hybrid search |
| Answer | Does it match the retrieved chunks | Prompt, then the LLM |
| Refusal | Does it say "not found" for out-of-scope questions | Score threshold, prompt |

## 4. Known limitations

| Question type | Why it is hard | Possible fix |
|---|---|---|
| Comparing two periods | The top 5 may all come from one period | Search each period separately, then merge |
| "How many dynasties were there?" | RAG sees only a few chunks and cannot count the whole set | Answer from metadata |
| "When did he die?" | "He" is unknown | Rewrite the question using chat history |

## 5. Learning path

1. Download 2-3 articles (Lý and Trần dynasties) and read the raw files.
2. Chunk them, print the chunks and read some.
3. Load into Milvus and view them in Attu.
4. Search without the LLM and check which chunks come back.
5. Connect the LLM.
6. Measure, tune, then ingest the remaining periods.
