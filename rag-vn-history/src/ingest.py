"""Step 3: chunk every raw article, embed the chunks and store them in Milvus."""
from dataclasses import asdict

from src import vector_store
from src.chunking import chunk_article
from src.config import RAW_DATA_DIR
from src.embedding import embed


def main() -> None:
    vector_store.ensure_collection()
    for path in sorted(RAW_DATA_DIR.glob("*.md")):
        chunks = chunk_article(path)
        vectors = embed([chunk.text for chunk in chunks])
        rows = [asdict(chunk) | {"vector": vector} for chunk, vector in zip(chunks, vectors)]
        vector_store.replace_article(chunks[0].title, rows)
        print(f"{chunks[0].title}: {len(rows)} chunks stored")
    print(f"Collection now holds {vector_store.count()} chunks")


if __name__ == "__main__":
    main()
