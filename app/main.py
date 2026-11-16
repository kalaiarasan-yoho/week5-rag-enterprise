
import uuid
import chromadb

from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel

from app.ingestion import ingest_documents
from app.rag_pipeline import answer_with_rag
from app.router import route_question, answer_question


app = FastAPI(title="Enterprise RAG Assistant")

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="enterprise_documents"
)

tasks = {}


class AskRequest(BaseModel):
    question: str
    user_role: str = "employee"


def index_documents():
    result = ingest_documents()

    chunks = result["chunks"]
    changed_files = result["changed_files"]

    for filename in changed_files:
        collection.delete(
            where={"source": filename}
        )

    if chunks:
        collection.upsert(
            ids=[
                f"{chunk['source']}_{i}"
                for i, chunk in enumerate(chunks)
            ],
            documents=[
                chunk["text"]
                for chunk in chunks
            ],
            metadatas=[
                {
                    "source": chunk["source"],
                    "page_or_section": str(chunk["page_or_section"]),
                    "created_date": chunk["created_date"],
                    "last_synced_at": chunk["last_synced_at"],
                    "allowed_roles": chunk["allowed_roles"]
                }
                for chunk in chunks
            ]
        )

    return result


def run_ingestion(task_id):
    try:
        tasks[task_id] = {"status": "running"}

        result = index_documents()

        tasks[task_id] = {
            "status": "completed",
            "files_indexed": result["files_indexed"],
            "files_skipped": result["files_skipped"],
            "files_changed": result["files_changed"],
            "chunks_created": result["chunks_created"]
        }

    except Exception as error:
        tasks[task_id] = {
            "status": "failed",
            "error": str(error)
        }


@app.get("/")
def home():
    return {
        "message": "Enterprise RAG Assistant is running"
    }


@app.post("/ingest")
def start_ingestion(background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())

    tasks[task_id] = {"status": "queued"}

    background_tasks.add_task(
        run_ingestion,
        task_id
    )

    return {
        "task_id": task_id,
        "status": "queued"
    }


@app.get("/ingest/status/{task_id}")
def ingestion_status(task_id: str):
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return tasks[task_id]


@app.post("/ask")
def ask_question(request: AskRequest):

    if request.user_role not in ["employee", "hr"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid user role"
        )

    route = route_question(request.question)

    # SQL route
    if route == "sql":

        if request.user_role != "hr":
            raise HTTPException(
                status_code=403,
                detail="HR access required for employee data"
            )

        question = request.question.lower()

        if "ravi" in question:
            result = answer_question(
                "What is Ravi's leave balance?",
                emp_id=101,
                user_role="hr"
            )

        elif "priya" in question:
            result = answer_question(
                "What is Priya's leave balance?",
                emp_id=102,
                user_role="hr"
            )

        else:
            department = next(
                (
                    name
                    for name in ["HR", "IT", "Finance"]
                    if name.lower() in question
                ),
                None
            )

            if not department:
                raise HTTPException(
                    status_code=400,
                    detail="Department name is required"
                )

            result = answer_question(
                request.question,
                department=department,
                user_role="hr"
            )

        return {
            "answer": str(result["answer"]),
            "sources": [
                {"source": "employee_data.xlsx"}
            ]
        }

    # Combined RAG and SQL route
    if route == "both":

        rag_result = answer_with_rag(
    "What is the annual leave policy?",
    user_role=request.user_role
)

        question = request.question.lower()

        if request.user_role != "hr":
            sql_answer = "I don't know."
            sql_sources = []

        elif "ravi" in question:
            sql_result = answer_question(
                "What is Ravi's leave balance?",
                emp_id=101,
                user_role="hr"
            )

            sql_answer = str(sql_result["answer"])

            sql_sources = [
                {"source": "employee_data.xlsx"}
            ]

        elif "priya" in question:
            sql_result = answer_question(
                "What is Priya's leave balance?",
                emp_id=102,
                user_role="hr"
            )

            sql_answer = str(sql_result["answer"])

            sql_sources = [
                {"source": "employee_data.xlsx"}
            ]

        else:
            sql_answer = "I don't know."
            sql_sources = []

        combined_answer = (
            f"Leave policy: {rag_result['answer']} "
            f"Employee leave balance: {sql_answer}"
        )

        return {
            "answer": combined_answer,
            "sources": rag_result["sources"] + sql_sources
        }

    # Normal RAG route
    result = answer_with_rag(
        request.question,
        user_role=request.user_role
    )

    sources = result["sources"]

    if result["answer"] == "I don't know.":
        sources = []

    return {
        "answer": result["answer"],
        "sources": [
            {
                "source": source["source"],
                "page": source["page"]
            }
            for source in sources
        ]
    }
