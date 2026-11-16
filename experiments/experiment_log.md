# Week 5 – RAG Evaluation Experiment Log

## Experiment 1 – Initial RAG pipeline

**Configuration:** Vector-based RAG with role-based filtering.

**Dataset:** 15 golden questions (12 answerable and 3 unanswerable).

| Metric | Score |
|---|---:|
| Faithfulness | 0.667 |
| Answer Relevancy | 0.469 |
| Context Precision | 0.522 |
| Context Recall | 0.733 |

**Observation:** Structured employee data questions sometimes failed because the correct Excel chunks were ranked too low.

## Experiment 2 – Hybrid enterprise routing

**Configuration:** SQL routing for structured employee data and RAG for document-based questions.

| Metric | Score |
|---|---:|
| Faithfulness | 0.733 |
| Answer Relevancy | 0.459 |
| Context Precision | 0.656 |
| Context Recall | 0.800 |

**Observation:** SQL routing successfully resolved the IT department employee-count question. The system returned 25 employees.

## Comparison

- Faithfulness improved from 0.667 to 0.733.
- Answer relevancy decreased slightly from 0.469 to 0.459.
- Context precision improved from 0.522 to 0.656.
- Context recall improved from 0.733 to 0.800.

## Failure Analysis

1. IT department employee count: Initially failed because vector retrieval ranked the correct Excel row too low. Fixed by routing structured department questions to SQL.
2. Maternity leave duration: The available documents do not specify the answer. The system correctly returned "I don't know."
3. Travel reimbursement deadline: The available documents do not specify the answer. The system correctly returned "I don't know."

## Improvement Implemented

Integrated SQL tools with the question router and updated the RAGAS evaluation to use SQL for structured HR data questions.

## Final Evaluation Status

- Questions evaluated: 15
- Metric errors: 0
- SQL department routing: Tested successfully
- HR role access: Tested successfully
- Employee role restrictions: Tested successfully
- Further improvement needed: Answer relevancy and abstention evaluation.
