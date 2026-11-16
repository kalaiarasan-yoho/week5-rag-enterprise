
from app.search import (
    bm25_search,
    vector_search,
    hybrid_search
)
from app.reranker import rerank_results


# Test questions and expected source documents
test_questions = [
    {
        "question": "How many annual leave days do employees receive?",
        "expected_source": "employee_policy.pdf"
    },
    {
        "question": "What is the HR policy code?",
        "expected_source": "employee_policy.pdf"
    },
    {
        "question": "What documents are required for sick leave?",
        "expected_source": "employee_policy.pdf"
    },
    {
        "question": "Who approves leave requests?",
        "expected_source": "employee_policy.pdf"
    },
    {
        "question": "What are the company attendance rules?",
        "expected_source": "employee_handbook.docx"
    },
    {
        "question": "How many employees are in HR?",
        "expected_source": "employee_data.xlsx"
    },
    {
        "question": "What is Ravi's leave balance?",
        "expected_source": "employee_data.xlsx"
    },
    {
        "question": "What is Priya's leave balance?",
        "expected_source": "employee_data.xlsx"
    },
    {
        "question": "What is the IT department employee count?",
        "expected_source": "employee_data.xlsx"
    },
    {
        "question": "Where should employees ask policy questions?",
        "expected_source": "employee_handbook.docx"
    }
]


def get_hit_at_3(results, expected_source):
    return int(
        any(
            result["metadata"]["source"] == expected_source
            for result in results[:3]
        )
    )


def evaluate_search():
    methods = {
        "BM25": bm25_search,
        "Vector": lambda q, top_k: (
            [
                {
                    "text": doc,
                    "metadata": metadata
                }
                for doc, metadata in zip(
                    vector_search(q, top_k)["documents"][0],
                    vector_search(q, top_k)["metadatas"][0]
                )
            ]
        ),
        "Hybrid": hybrid_search
    }

    totals = {
        "BM25": 0,
        "Vector": 0,
        "Hybrid": 0,
        "Hybrid + Reranker": 0
    }

    for item in test_questions:
        question = item["question"]
        expected = item["expected_source"]

        for method_name, search_function in methods.items():
            results = search_function(question, top_k=3)
            totals[method_name] += get_hit_at_3(
                results, expected
            )

        hybrid_results = hybrid_search(question, top_k=20)
        reranked = rerank_results(
            question, hybrid_results, top_k=3
        )

        totals["Hybrid + Reranker"] += get_hit_at_3(
            reranked, expected
        )

    print("\nSEARCH EVALUATION - HIT@3")
    print("-------------------------")

    for method, hits in totals.items():
        accuracy = hits / len(test_questions) * 100

        print(
            f"{method}: {hits}/{len(test_questions)} "
            f"= {accuracy:.2f}%"
        )


if __name__ == "__main__":
    evaluate_search()
