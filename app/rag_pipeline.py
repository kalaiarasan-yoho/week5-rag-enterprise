
from langchain_ollama import ChatOllama
from app.security import search_with_role

# Local Qwen model
llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0
)


def answer_with_rag(question, user_role="employee"):
    # Retrieve only documents the user is allowed to access
    results = search_with_role(
        question,
        user_role=user_role,
        top_k=3
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    contexts = []

    for document, metadata in zip(documents, metadatas):
        source = metadata.get("source", "Unknown")
        page = metadata.get("page_or_section", "Unknown")

        contexts.append(
            f"Source: {source}, Page/Section: {page}\n"
            f"{document}"
        )

    context_text = "\n\n".join(contexts)

    if not context_text.strip():
        return {
            "answer": "I don't know.",
            "contexts": [],
            "sources": []
        }

    prompt = f"""
You are an enterprise document assistant.

Answer the question using ONLY the supplied context.

Rules:
1. Do not use outside knowledge.
2. If the context does not contain the answer, reply exactly:
   I don't know.
3. Never invent facts or numbers.
4. Give a short, direct answer.

Context:
{context_text}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    return {
        "answer": response.content.strip(),
        "contexts": contexts,
        "sources": [
            {
                "source": metadata.get("source"),
                "page": metadata.get("page_or_section")
            }
            for metadata in metadatas
        ]
    }


if __name__ == "__main__":
    result = answer_with_rag(
        "How many days of annual leave do employees receive?",
        user_role="employee"
    )

    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

