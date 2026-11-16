
import json
import asyncio
import re
from pathlib import Path

from langchain_ollama import ChatOllama, OllamaEmbeddings
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import (
    Faithfulness,
    AnswerRelevancy,
    LLMContextPrecisionWithoutReference,
    LLMContextRecall,
)
from ragas.dataset_schema import SingleTurnSample

from app.rag_pipeline import answer_with_rag
from app.router import answer_question


llm = LangchainLLMWrapper(
    ChatOllama(model="qwen2.5:7b", temperature=0)
)

embeddings = LangchainEmbeddingsWrapper(
    OllamaEmbeddings(model="nomic-embed-text")
)

faithfulness = Faithfulness(llm=llm)
answer_relevancy = AnswerRelevancy(llm=llm, embeddings=embeddings)
context_precision = LLMContextPrecisionWithoutReference(llm=llm)
context_recall = LLMContextRecall(llm=llm)


EMPLOYEE_IDS = {
    "ravi": 101,
    "priya": 102
}


def load_questions():
    with open("data/golden.jsonl", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def get_answer(item):
    question = item["question"]
    role = item["role"]
    lower_question = question.lower()

    # Department questions use SQL
    if "department" in lower_question and role == "hr":
        match = re.search(
            r"\b(HR|IT|Finance)\b",
            question,
            re.IGNORECASE
        )

        if match:
            department = match.group(1).upper()
            result = answer_question(
                question,
                department=department,
                user_role=role
            )
            answer = str(result["answer"])

            return answer, [
                f"SQL result: {department} department has {answer} employees."
            ], [{
                "source": "employee_data.xlsx",
                "page": "Departments"
            }]

    # Employee leave balance questions use SQL
    if "leave balance" in lower_question and role == "hr":
        for name, emp_id in EMPLOYEE_IDS.items():
            if name in lower_question:
                result = answer_question(
                    question,
                    emp_id=emp_id,
                    user_role=role
                )
                answer = str(result["answer"])

                return answer, [
                    f"SQL result: {name.title()} has a leave balance of {answer}."
                ], [{
                    "source": "employee_data.xlsx",
                    "page": "Leave"
                }]

    # Other questions use RAG
    result = answer_with_rag(question, user_role=role)

    return result["answer"], result["contexts"], result["sources"]


async def evaluate():
    questions = load_questions()
    results = []

    for number, item in enumerate(questions, start=1):
        question = item["question"]

        print(f"\nEvaluating {number}/{len(questions)}: {question}")

        response, contexts, sources = get_answer(item)

        sample = SingleTurnSample(
            user_input=question,
            response=response,
            retrieved_contexts=contexts,
            reference=item["ground_truth"]
        )

        scores = {}

        try:
            scores["faithfulness"] = await faithfulness.single_turn_ascore(sample)
            scores["answer_relevancy"] = await answer_relevancy.single_turn_ascore(sample)
            scores["context_precision"] = await context_precision.single_turn_ascore(sample)
            scores["context_recall"] = await context_recall.single_turn_ascore(sample)

        except Exception as error:
            print("Metric error:", error)
            scores["error"] = str(error)

        results.append({
            "question": question,
            "answer": response,
            "expected_answer": item["ground_truth"],
            "expected_source": item["expected_source"],
            "sources": sources,
            "answerable": item["answerable"],
            "role": item["role"],
            "scores": scores
        })

        print("Answer:", response)
        print("Sources:", sources)
        print("Scores:", scores)

    Path("experiments").mkdir(exist_ok=True)

    with open(
        "experiments/ragas_results.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nEvaluation completed.")
    print("Questions evaluated:", len(results))
    print("Results saved to experiments/ragas_results.json")


if __name__ == "__main__":
    asyncio.run(evaluate())
