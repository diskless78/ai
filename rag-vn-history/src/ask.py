"""Steps 4-5: find the closest chunks, then let the LLM answer from them.

Usage: python -m src.ask "question" [--period ly_dynasty] [--limit 5] [--full] [--search-only]
"""
import argparse

from src import vector_store
from src.embedding import embed
from src.llm import generate

# If even the closest chunk by meaning scores below this, the question is unrelated
MIN_SCORE = 0.35
TOP_K = 10  # chosen with eval/compare_search.py
NOT_FOUND = "Không tìm thấy trong tài liệu. / Not found in the documents."


def retrieve(question: str, limit: int = TOP_K, period: str | None = None) -> list[dict]:
    """Hybrid search; returns nothing for clearly unrelated questions."""
    vector = embed([question])[0]
    closest = vector_store.search(vector, 1, period)
    if not closest or closest[0]["distance"] < MIN_SCORE:
        return []
    return vector_store.hybrid_search(question, vector, limit, period)


def answer(question: str, limit: int = TOP_K, period: str | None = None) -> tuple[str, list[dict]]:
    """Return the answer and the chunks it was based on; [n] in the answer is chunk n."""
    hits = retrieve(question, limit, period)
    if not hits:
        return NOT_FOUND, []
    return generate(question, hits), hits


def print_hits(hits: list[dict], full: bool) -> None:
    for rank, hit in enumerate(hits, start=1):
        body = hit["text"].split("\n", 1)[1].replace("\n", " ")
        print(f"\n[{rank}] score {hit['distance']:.3f} | {hit['id']} | {hit['title']} > {hit['section']}")
        print(hit["text"] if full else f"    {body[:220]}...")


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the history knowledge base.")
    parser.add_argument("question")
    parser.add_argument("--limit", type=int, default=TOP_K)
    parser.add_argument("--period", help="for example ly_dynasty or tran_dynasty")
    parser.add_argument("--full", action="store_true", help="print whole chunks")
    parser.add_argument("--search-only", action="store_true", help="skip the LLM")
    args = parser.parse_args()

    if args.search_only:
        print_hits(retrieve(args.question, args.limit, args.period), args.full)
        return
    text, hits = answer(args.question, args.limit, args.period)
    print(f"\n{text}")
    if hits:
        print("\nSources:")
    for number, hit in enumerate(hits, start=1):
        print(f"  [{number}] {hit['title']} > {hit['section']} {hit['url']}")


if __name__ == "__main__":
    main()
