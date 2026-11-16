# Enterprise Document Connector Sync Design

## 1. Purpose
Synchronize documents from external enterprise
systems into our RAG knowledge base.

## 2. Data Sources
- SharePoint
- Google Drive
- Internal document storage

## 3. Synchronization Schedule
- Run automatic synchronization every 1 hour.
- Check for newly created documents.
- Check for modified documents.
- Skip unchanged documents.

## 4. Change Detection
Use SHA-256 file hashing to identify changes.

- New file: Index the document.
- Unchanged file: Skip indexing.
- Modified file: Delete old chunks and index new chunks.

## 5. Metadata
Each document stores:
- source
- created_date
- last_synced_at
- allowed_roles
- page_or_section

## 6. Security
Only authorized users can retrieve documents.
HR-only documents are restricted to HR users.

## 7. Monitoring
Store synchronization status, errors,
and last synchronization timestamp.

## 8. Expected Result
Documents remain updated in the RAG system
without creating duplicate chunks.