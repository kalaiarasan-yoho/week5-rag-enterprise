
import chromadb
import re
from rank_bm25 import BM25Okapi

client = chromadb.PersistentClient(path="data/chroma_db")
collection = client.get_or_create_collection(
    name="enterprise_documents"
)


def vector_search(question, top_k=5):
    return collection.query(
        query_texts=[question],
        n_results=top_k
    )


def bm25_search(question, top_k=5):
    results = collection.get(
        include=["documents", "metadatas"]
    )

    documents = results["documents"]

    tokenized_docs = [
        re.findall(r"[\w-]+", doc.lower())
        for doc in documents
    ]

    bm25 = BM25Okapi(tokenized_docs)

    query_tokens = re.findall(r"[\w-]+", question.lower())
    scores = bm25.get_scores(query_tokens)

    ranked = sorted(
        enumerate(scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        {
            "text": documents[index],
            "score": float(score),
            "metadata": results["metadatas"][index]
        }
        for index, score in ranked[:top_k]
    ]


def hybrid_search(question, top_k=5):
    bm25_results = bm25_search(question, top_k=20)
    vector_results = vector_search(question, top_k=20)

    combined_scores = {}

    for rank, result in enumerate(bm25_results, start=1):
        key = (result["metadata"]["source"], result["text"])

        combined_scores[key] = {
            "text": result["text"],
            "metadata": result["metadata"],
            "score": 1 / (60 + rank)
        }

    vector_documents = vector_results["documents"][0]
    vector_metadata = vector_results["metadatas"][0]

    for rank, (document, metadata) in enumerate(
        zip(vector_documents, vector_metadata), start=1
    ):
        key = (metadata["source"], document)

        if key not in combined_scores:
            combined_scores[key] = {
                "text": document,
                "metadata": metadata,
                "score": 0
            }

        combined_scores[key]["score"] += 1 / (60 + rank)

    # Boost exact keyword matches
    query_tokens = set(
        re.findall(r"[\w-]+", question.lower())
    )

    for item in combined_scores.values():
        document_tokens = set(
            re.findall(r"[\w-]+", item["text"].lower())
        )

        if query_tokens and query_tokens.issubset(document_tokens):
            item["score"] += 1.0

    ranked_results = sorted(
        combined_scores.values(),
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_results[:top_k]
