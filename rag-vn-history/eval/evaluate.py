"""Step 6: compare embedding models on retrieval and answer quality.

Usage: python -m eval.evaluate
Vectors are compared in memory (exact cosine search), so the Milvus collection is not touched.
"""
import csv
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from src import config
from src.chunking import chunk_article
from src.embedding import embed
from src.llm import generate, session

EVAL_DIR = Path(__file__).parent
TOP_K = 5
QWEN_INSTRUCTION = "Instruct: Given a question, retrieve passages that answer it\nQuery: "
REFUSALS = ("khong tim thay", "khong the tim thay", "khong co thong tin", "could not find", "couldn't find", "cannot find",
            "not found", "do not contain", "does not contain", "don't contain")


def qwen_embed(texts: list[str]) -> list[list[float]]:
    url = config.AI_ENDPOINT.replace("/chat/completions", "/embeddings")
    vectors = []
    for start in range(0, len(texts), 16):
        response = session.post(url, headers={"Authorization": f"Bearer {config.AI_API_KEY}"},
                                 json={"model": "qwen3-embedding", "input": texts[start:start + 16]}, timeout=(10, 180))
        response.raise_for_status()
        vectors += [item["embedding"] for item in response.json()["data"]]
    return vectors


# name -> (embedding function, prefix added to questions only)
MODELS = {
    "bge-m3": (embed, ""),
    "qwen3-embedding": (qwen_embed, ""),
    "qwen3-embedding + instruction": (qwen_embed, QWEN_INSTRUCTION),
}


def normalize(text: str) -> str:
    """Lowercase without Vietnamese accents, so 'Ly Cong Uan' matches 'Lý Công Uẩn'."""
    decomposed = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def answer_is_correct(row: dict, answer: str) -> bool:
    text = normalize(answer)
    if not row["evidence"]:
        return any(phrase in text for phrase in REFUSALS)
    return all(any(normalize(option) in text for option in group.split("|"))
               for group in row["answer"].split(";"))


def unit(vectors) -> np.ndarray:
    matrix = np.array(vectors)
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


def evaluate(name: str, rows: list[dict], chunks: list) -> dict:
    embed_texts, prefix = MODELS[name]
    started = time.time()
    documents = unit(embed_texts([chunk.text for chunk in chunks]))
    index_seconds = time.time() - started
    scores = unit(embed_texts([prefix + row["question"] for row in rows])) @ documents.T

    results = []
    for row, row_scores in zip(rows, scores):
        order = np.argsort(-row_scores)[:TOP_K]
        hits = [{"text": chunks[i].text, "distance": float(row_scores[i]), "id": chunks[i].id} for i in order]
        rank = None
        if row["evidence"]:
            rank = next((position for position, hit in enumerate(hits, start=1)
                         if any(part in hit["text"] for part in row["evidence"].split("|"))), None)
        results.append({"row": row, "hits": hits, "rank": rank, "top_score": hits[0]["distance"]})

    # No score threshold here, so every model is judged the same way
    with ThreadPoolExecutor(max_workers=4) as pool:
        answers = pool.map(lambda r: generate(r["row"]["question"], r["hits"]), results)
        for result, answer in zip(results, answers):
            result["answer"] = answer
            result["correct"] = answer_is_correct(result["row"], answer)
    return {"results": results, "index_seconds": index_seconds}


def summarize(results: list[dict], lang: str | None = None) -> dict:
    chosen = [r for r in results if lang in (None, r["row"]["lang"])]
    inside = [r for r in chosen if r["row"]["evidence"]]
    outside = [r for r in chosen if not r["row"]["evidence"]]
    return {
        "hit@1": sum(r["rank"] == 1 for r in inside) / len(inside),
        "hit@5": sum(r["rank"] is not None for r in inside) / len(inside),
        "MRR": sum(1 / r["rank"] for r in inside if r["rank"]) / len(inside),
        "answers": f"{sum(r['correct'] for r in inside)}/{len(inside)}",
        "refusals": f"{sum(r['correct'] for r in outside)}/{len(outside)}",
    }


def main() -> None:
    with (EVAL_DIR / "questions.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    chunks = [c for path in sorted(config.RAW_DATA_DIR.glob("*.md")) for c in chunk_article(path)]

    table = ["| Model | Lang | hit@1 | hit@5 | MRR | Correct answers | Correct refusals |",
             "|---|---|---|---|---|---|---|"]
    details = []
    for name in MODELS:
        run = evaluate(name, rows, chunks)
        for lang in ("vi", "en", None):
            s = summarize(run["results"], lang)
            table.append(f"| {name} | {lang or 'all'} | {s['hit@1']:.2f} | {s['hit@5']:.2f} | {s['MRR']:.2f} "
                         f"| {s['answers']} | {s['refusals']} |")
        original = [r for r in run["results"] if int(r["row"]["id"]) <= 16]
        s = summarize(original)
        details_original = (f"Original 16 questions only: hit@1 {s['hit@1']:.2f}, hit@5 {s['hit@5']:.2f}, "
                            f"MRR {s['MRR']:.2f}, answers {s['answers']}.")
        inside = [r["top_score"] for r in run["results"] if r["row"]["evidence"]]
        outside = [r["top_score"] for r in run["results"] if not r["row"]["evidence"]]
        details.append(f"\n## {name}\n\nEmbedding {len(chunks)} chunks took {run['index_seconds']:.1f} s. "
                       f"Lowest top score in scope: {min(inside):.3f}. "
                       f"Highest top score out of scope: {max(outside):.3f}.\n\n{details_original}\n")
        for r in run["results"]:
            if (r["row"]["evidence"] and r["rank"] != 1) or not r["correct"]:
                details.append(f"- Q{r['row']['id']} {r['row']['lang']}: rank {r['rank']}, "
                               f"answer {'ok' if r['correct'] else 'WRONG'} | {r['row']['question']}"
                               + ("" if r["correct"] else f"\n  - got: {r['answer'][:250]!r}"))

    report = (f"# Evaluation results\n\n{len(rows)} questions, {len(chunks)} chunks, top {TOP_K}, "
              f"LLM `{config.AI_MODEL}`.\n\n" + "\n".join(table) + "\n" + "\n".join(details) + "\n")
    (EVAL_DIR / "results.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
