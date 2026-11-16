# Enterprise RAG Assistant – Week 5 Assessment

## 1. Project Overview

This project implements an Enterprise Retrieval-Augmented Generation (RAG) Assistant using FastAPI, ChromaDB, Ollama, and SQLite.

The application retrieves information from company documents and employee data. It supports document ingestion, hybrid search, reranking, role-based access control, SQL queries, and RAG evaluation.

## 2. Technologies Used

- Python
- FastAPI
- ChromaDB
- Ollama (Qwen 2.5 7B)
- Nomic Embed Text
- SQLite
- BM25 Search
- Vector Search
- RRF Hybrid Search
- Cross-Encoder Reranking
- RAGAS
- Pytest
- PyMuPDF
- OCR
- Pandas and OpenPyXL

## 3. Project Structure

```text
week5-rag-enterprise/
│
├── app/
│   ├── main.py
│   ├── ingestion.py
│   ├── pdf_loader.py
│   ├── docx_loader.py
│   ├── excel_loader.py
│   ├── ocr_loader.py
│   ├── chunking.py
│   ├── hashing.py
│   ├── search.py
│   ├── reranker.py
│   ├── rag_pipeline.py
│   ├── ragas_evaluation.py
│   ├── evaluation.py
│   ├── router.py
│   ├── security.py
│   └── sql_tools.py
│
├── documents/
│   ├── employee_policy.pdf
│   ├── scanned_safety_policy.pdf
│   ├── employee_handbook.docx
│   └── employee_data.xlsx
│
├── data/
│   ├── chroma_db/
│   ├── enterprise.db
│   ├── file_hashes.json
│   └── golden.jsonl
│
├── experiments/
│   ├── experiment_log.md
│   └── ragas_results.json
│
├── reports/
│   ├── client_summary.md
│   └── connector_sync_design.md
│
├── tests/
│   ├── test_security.py
│   └── test_sql_security.py
│
├── requirements.txt
└── README.md
```

## 4. Main Features

### Multi-format Document Ingestion
- PDF document loading
- Scanned PDF OCR support
- DOCX document loading
- Excel document loading
- Document hashing and change detection
- Automatic document chunking

### Hybrid Search and Reranking
- BM25 keyword search
- Vector similarity search
- Reciprocal Rank Fusion (RRF)
- Cross-encoder reranking

### Enterprise Data and Security
- Employee leave balance lookup
- Department employee count
- Parameterized SQL queries
- HR and employee role-based access
- Protection against SQL injection

### RAG Assistant API
- Document-based question answering
- Context-based responses
- Source document references
- Unanswerable question handling
- Combined RAG and SQL responses

### Evaluation
- Golden question dataset
- Hit@3 search comparison
- RAGAS evaluation
- Experiment tracking
- Client summary report

## 5. Installation

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install and start Ollama separately. Download the required models:

```powershell
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

Make sure the Ollama service is running.

## 6. Run the Application

From the project root directory:

```powershell
python -m uvicorn app.main:app --reload --port 8001
```

Open the Swagger API documentation:

http://127.0.0.1:8001/docs

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application health |
| POST | `/ingest` | Start document ingestion |
| GET | `/ingest/status/{task_id}` | Check ingestion status |
| POST | `/ask` | Ask questions using RAG and SQL |

## 8. Sample API Request

```json
{
  "question": "Explain the leave policy and tell me Ravi's leave balance.",
  "user_role": "hr"
}
```

Expected result includes:
- Annual leave policy: 20 days
- Ravi's leave balance: 12 days
- Relevant document sources

## 9. Security Validation

Test results:

- HR users can access authorized employee data.
- Employees cannot access HR-only employee records.
- Unauthorized employee requests return HTTP 403.
- SQL injection test passed.
- Read-only database access blocks write operations.

## 10. Test Execution

Run:

```powershell
python -m pytest -v
```

Latest test result:

**4 passed, 14 warnings**

## 11. Evaluation Results

The project includes BM25, vector, hybrid, and reranked search comparisons.

RAGAS evaluation results are saved in:

- `experiments/ragas_results.json`
- `experiments/experiment_log.md`

The client-facing summary is available in `reports/client_summary.md`.

## 12. Conclusion

This project demonstrates an enterprise document question-answering system with multi-format ingestion, hybrid retrieval, SQL integration, role-based security, and evaluation.

It provides a foundation for building secure enterprise knowledge assistants.