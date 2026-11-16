
from sentence_transformers import CrossEncoder

# Load the reranking model
reranker_model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank_results(question, results, top_k=5):
    if not results:
        return []

    pairs = [
        [question, result["text"]]
        for result in results
    ]

    scores = reranker_model.predict(pairs)

    for result, score in zip(results, scores):
        result["rerank_score"] = float(score)

    ranked_results = sorted(
        results,
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_results[:top_k]
