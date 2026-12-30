"""Compare search settings (vector or hybrid, 5 or 10 chunks) on the real Milvus collection.

Usage: python -m eval.compare_search
"""
import csv
from concurrent.futures import ThreadPoolExecutor

from eval.evaluate import EVAL_DIR, answer_is_correct, summarize
from src import config, vector_store
from src.embedding import embed
from src.llm import generate

SETTINGS = [("vector", 5), ("vector", 10), ("hybrid", 5), ("hybrid", 10)]


def run(mode: str, limit: int, rows: list[dict], vectors: list) -> list[dict]:
    results = []
    for row, vector in zip(rows, vectors):
        if mode == "hybrid":
            hits = vector_store.hybrid_search(row["question"], vector, limit)
        else:
            hits = vector_store.search(vector, limit)
        rank = None
        if row["evidence"]:
            rank = next((position for position, hit in enumerate(hits, start=1)
                         if any(part in hit["text"] for part in row["evidence"].split("|"))), None)
        results.append({"row": row, "hits": hits, "rank": rank})
    with ThreadPoolExecutor(max_workers=4) as pool:
        answers = pool.map(lambda r: generate(r["row"]["question"], r["hits"]), results)
        for result, answer in zip(results, answers):
            result["correct"] = answer_is_correct(result["row"], answer)
    return results


def main() -> None:
    with (EVAL_DIR / "questions.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    vectors = embed([row["question"] for row in rows])

    table = ["| Search | Chunks | hit@1 | In top chunks | MRR | Correct answers | Correct refusals |",
             "|---|---|---|---|---|---|---|"]
    details = []
    for mode, limit in SETTINGS:
        results = run(mode, limit, rows, vectors)
        s = summarize(results)
        table.append(f"| {mode} | {limit} | {s['hit@1']:.2f} | {s['hit@5']:.2f} | {s['MRR']:.2f} "
                     f"| {s['answers']} | {s['refusals']} |")
        wrong = [f"Q{r['row']['id']} {r['row']['lang']}" for r in results if not r["correct"]]
        details.append(f"- {mode} {limit}: wrong answers: {', '.join(wrong) or 'none'}")

    report = (f"# Search comparison\n\n{len(rows)} questions, {vector_store.count()} chunks, "
              f"LLM `{config.AI_MODEL}`, embedding `{config.EMBEDDING_MODEL}`.\n\n"
              + "\n".join(table) + "\n\n" + "\n".join(details) + "\n")
    (EVAL_DIR / "results-search.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
