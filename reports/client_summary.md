# Week 5 – RAG + Enterprise Data
## Client Summary

### 1. Project Objective
Develop an enterprise assistant that retrieves information from company documents and answers employee questions using secure data access.

### 2. Implementation Completed
- Multi-format document ingestion: PDF, scanned PDF, DOCX and Excel.
- OCR support for scanned PDF documents.
- Document chunking and metadata storage using ChromaDB.
- File hashing to detect unchanged and modified documents.
- BM25 and vector search with Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking.
- Role-based document access for Employee and HR users.
- Parameterized SQL tools for employee leave balances and department counts.
- Question routing between document-based RAG and structured SQL data.
- Golden evaluation dataset containing 15 questions.

### 3. Search Performance

| Search Method | Hit@3 |
|---|---:|
| BM25 | 90% |
| Vector Search | 100% |
| Hybrid Search | 100% |
| Hybrid + Reranking | 100% |

### 4. RAG Evaluation Results

| Metric | Initial | Improved |
|---|---:|---:|
| Faithfulness | 0.667 | 0.733 |
| Answer Relevancy | 0.469 | 0.459 |
| Context Precision | 0.522 | 0.656 |
| Context Recall | 0.733 | 0.800 |

Three out of four evaluation metrics improved. Answer relevancy decreased slightly and needs further improvement.

### 5. Failure Analysis and Improvement
- Structured IT department count initially failed because the relevant Excel information was ranked too low in vector retrieval.
- Integrated SQL routing for structured employee data.
- The IT department count now returns 25 employees.
- Unanswerable questions are designed to return "I don't know" instead of inventing information.

### 6. Security Validation
- Employee users cannot retrieve HR-only leave balance information.
- HR users can access authorized employee data.
- SQL injection input was tested using parameterized queries.
- Read-only database access blocked a DROP TABLE attempt.

### 7. Conclusion and Future Improvements
The project demonstrates document ingestion, enterprise search, SQL integration, role-based security and RAG evaluation.

Further improvements include increasing answer relevancy, strengthening unanswerable-question evaluation, and completing asynchronous ingestion and synchronization features.

**Project:** Week 5 – RAG + Enterprise Data  
**Evaluation Dataset:** 15 questions  
**Evaluation Metric Errors:** 0