from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50
    )

    chunks = []

    for document in documents:
        text_chunks = splitter.split_text(document["text"])

        for chunk in text_chunks:
            chunks.append({
                "text": chunk,
                "source": document["source"],
                "page_or_section": document["page_or_section"],
                "created_date": document.get("created_date"),
                "last_synced_at": document.get("last_synced_at"),
                "allowed_roles": document.get(
                    "allowed_roles",
                    ["employee", "hr"]
                )
            })

    return chunks