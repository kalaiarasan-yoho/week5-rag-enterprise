from pathlib import Path
from datetime import datetime, timezone
import json

from app.pdf_loader import load_pdf
from app.ocr_loader import load_scanned_pdf
from app.docx_loader import load_docx
from app.excel_loader import load_excel
from app.chunking import create_chunks
from app.hashing import calculate_file_hash


HASH_FILE = Path("data/file_hashes.json")


def load_document(file_path):
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".docx":
        return load_docx(path)

    if extension == ".xlsx":
        return load_excel(path)

    if extension == ".pdf":
        if path.name == "scanned_safety_policy.pdf":
            return load_scanned_pdf(path)
        return load_pdf(path)

    raise ValueError(f"Unsupported file format: {extension}")


def ingest_documents(folder="documents"):
    folder_path = Path(folder)
    folder_path.mkdir(exist_ok=True)
    HASH_FILE.parent.mkdir(exist_ok=True)

    if HASH_FILE.exists():
        old_hashes = json.loads(HASH_FILE.read_text())
    else:
        old_hashes = {}

    new_hashes = old_hashes.copy()
    all_documents = []

    indexed = 0
    skipped = 0
    changed = 0
    changed_files = []

    for file_path in folder_path.glob("*"):
        if not file_path.is_file():
            continue

        filename = file_path.name
        file_hash = calculate_file_hash(file_path)

        if old_hashes.get(filename) == file_hash:
            skipped += 1
            continue

        documents = load_document(file_path)

        now = datetime.now(timezone.utc).isoformat()

        for document in documents:
            document["created_date"] = datetime.fromtimestamp(
                file_path.stat().st_ctime,
                timezone.utc
            ).isoformat()

            document["last_synced_at"] = now

            document["allowed_roles"] = (
                ["hr"]
                if filename == "employee_data.xlsx"
                else ["employee", "hr"]
            )

        all_documents.extend(documents)

        if filename in old_hashes:
            changed += 1
        else:
            indexed += 1

        changed_files.append(filename)
        new_hashes[filename] = file_hash

    chunks = create_chunks(all_documents)

    HASH_FILE.write_text(json.dumps(new_hashes, indent=4))

    return {
        "files_indexed": indexed,
        "files_skipped": skipped,
        "files_changed": changed,
        "changed_files": changed_files,
        "documents_loaded": len(all_documents),
        "chunks_created": len(chunks),
        "chunks": chunks
    }


if __name__ == "__main__":
    result = ingest_documents()

    print("INGESTION REPORT")
    print("----------------")
    print("New files indexed:", result["files_indexed"])
    print("Unchanged files skipped:", result["files_skipped"])
    print("Changed files:", result["files_changed"])
    print("Chunks created:", result["chunks_created"])