"""Milvus access through its REST API (works over the ingress and inside the cluster)."""
import json

import requests

from src import config

session = requests.Session()
session.headers["Authorization"] = f"Bearer {config.MILVUS_USER}:{config.MILVUS_PASSWORD}"


def call(path: str, **body):
    body = {"dbName": config.MILVUS_DB, "collectionName": config.COLLECTION_NAME} | body
    response = session.post(f"{config.MILVUS_URI}/v2/vectordb/{path}", json=body, timeout=60)
    response.raise_for_status()
    result = response.json()
    if result["code"] != 0:
        raise RuntimeError(f"Milvus {path}: {result['message']}")
    return result.get("data")


def varchar(name: str, max_length: int, primary: bool = False) -> dict:
    # max_length is in bytes; Vietnamese characters take up to 3 bytes each
    return {"fieldName": name, "dataType": "VarChar", "isPrimary": primary,
            "elementTypeParams": {"max_length": max_length}}


def ensure_collection() -> None:
    if call("collections/has")["has"]:
        return
    fields = [
        varchar("id", 64, primary=True),
        {"fieldName": "vector", "dataType": "FloatVector",
         "elementTypeParams": {"dim": config.EMBEDDING_DIM}},
        # enable_analyzer lets Milvus split the text into words for BM25 keyword search
        {"fieldName": "text", "dataType": "VarChar",
         "elementTypeParams": {"max_length": 8192, "enable_analyzer": True}},
        {"fieldName": "sparse", "dataType": "SparseFloatVector"},
        varchar("title", 256),
        varchar("section", 512),
        varchar("period", 64),
        {"fieldName": "sort_order", "dataType": "Int64"},
        varchar("url", 512),
    ]
    call("collections/create",
         schema={"autoId": False, "enableDynamicField": False, "fields": fields,
                 # Milvus fills "sparse" from "text" on insert
                 "functions": [{"name": "text_bm25", "type": "BM25",
                                "inputFieldNames": ["text"], "outputFieldNames": ["sparse"]}]},
         indexParams=[{"fieldName": "vector", "indexName": "vector_index", "metricType": "COSINE",
                       "indexType": "HNSW", "params": {"M": 16, "efConstruction": 200}},
                      {"fieldName": "sparse", "indexName": "sparse_index", "metricType": "BM25",
                       "indexType": "SPARSE_INVERTED_INDEX"}],
         params={"consistencyLevel": "Strong"})


def replace_article(title: str, rows: list[dict]) -> None:
    """Delete the old chunks of an article before inserting, so nothing stale remains."""
    call("entities/delete", filter=f"title == {json.dumps(title, ensure_ascii=False)}")
    for start in range(0, len(rows), 50):
        call("entities/insert", data=rows[start:start + 50])


def count() -> int:
    return int(call("entities/query", filter="", outputFields=["count(*)"])[0]["count(*)"])


def search(vector: list[float], limit: int = 5, period: str | None = None) -> list[dict]:
    """Return the chunks closest to the vector; a higher distance value means more similar."""
    body = {"data": [vector], "annsField": "vector", "limit": limit,
            "outputFields": ["id", "title", "section", "text", "url"]}
    if period:
        body["filter"] = f"period == {json.dumps(period)}"
    return call("entities/search", **body)


def hybrid_search(question: str, vector: list[float], limit: int = 5, period: str | None = None) -> list[dict]:
    """Merge meaning search and keyword (BM25) search with Reciprocal Rank Fusion.

    The distance of a hit is its fusion score: only useful for ordering.
    """
    condition = {"filter": f"period == {json.dumps(period)}"} if period else {}
    searches = [
        {"data": [vector], "annsField": "vector", "limit": 20} | condition,
        {"data": [question], "annsField": "sparse", "limit": 20} | condition,
    ]
    return call("entities/hybrid_search", search=searches, limit=limit,
                rerank={"strategy": "rrf", "params": {"k": 60}},
                outputFields=["id", "title", "section", "text", "url"])
