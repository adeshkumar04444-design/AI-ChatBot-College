
from pathlib import Path
import re
import json
import hashlib


PROCESSED_DIR = Path("data/processed_documents")
OUTPUT_FILE = Path("data/chunks.json")

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# ==================================
# 1. TEXT CLEANING
# ==================================

def clean_text(text):

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==================================
# 2. CHUNK GENERATION
# ==================================

def split_into_chunks(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk_text = " ".join(words[start:end])

        if chunk_text.strip():
            chunks.append(chunk_text.strip())

        if end >= len(words):
            break

        start = end - overlap

    return chunks


# ==================================
# 3. DOCUMENT IDENTIFICATION
# ==================================

def get_document_id(file_path):

    file_path = Path(file_path)

    relative_path = file_path.relative_to(
        PROCESSED_DIR
    )

    relative_path = relative_path.as_posix()

    # Convert cleaned text path to original PDF path
    source_path = relative_path.replace(
        "_cleaned.txt",
        ".pdf"
    )

    document_id = hashlib.sha256(
        source_path.encode("utf-8")
    ).hexdigest()[:16]

    return document_id


# ==================================
# 4. PROCESS ONE DOCUMENT
# ==================================

def create_document_chunks(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Cleaned document not found: {file_path}"
        )

    if not file_path.name.endswith("_cleaned.txt"):
        raise ValueError(
            "Only cleaned text files are supported."
        )

    document_text = file_path.read_text(
        encoding="utf-8"
    )

    # Remove PAGE headings before chunking
    document_text = re.sub(
        r"(?m)^PAGE\s+\d+\s*$",
        "",
        document_text
    )

    document_text = clean_text(document_text)

    chunks = split_into_chunks(document_text)

    document_id = get_document_id(file_path)

    document_name = file_path.stem.replace(
        "_cleaned",
        ""
    )

    document_chunks = []

    for index, chunk in enumerate(chunks, start=1):

        document_chunks.append({
            "chunk_id": f"{document_id}_{index}",
            "document_id": document_id,
            "document": document_name,
            "text": chunk
        })

    return document_chunks


# ==================================
# 5. UPDATE CHUNKS INCREMENTALLY
# ==================================

def update_chunks(
    changed_files=None,
    deleted_document_ids=None,
    rebuild=False
):

    changed_files = changed_files or []
    deleted_document_ids = deleted_document_ids or []

    changed_document_ids = {
        get_document_id(file_path)
        for file_path in changed_files
    }

    affected_document_ids = (
        changed_document_ids |
        set(deleted_document_ids)
    )

    # Load existing chunks unless full rebuild is requested
    if rebuild:

        all_chunks = []

    elif OUTPUT_FILE.exists():

        with OUTPUT_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:

            all_chunks = json.load(file)

        if not isinstance(all_chunks, list):
            raise ValueError(
                "Invalid chunks.json format."
            )

        # Remove chunks belonging to changed or deleted documents
        all_chunks = [
            chunk
            for chunk in all_chunks
            if chunk.get("document_id")
            not in affected_document_ids
        ]

    else:

        all_chunks = []

    # Generate chunks only for changed documents
    for file_path in changed_files:

        print(f"\nChunking: {file_path}")

        document_chunks = create_document_chunks(
            file_path
        )

        all_chunks.extend(document_chunks)

        print(
            f"Chunks created: {len(document_chunks)}"
        )

    # Save updated chunks safely
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_file = OUTPUT_FILE.with_suffix(".tmp")

    try:

        with temp_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                all_chunks,
                file,
                indent=4,
                ensure_ascii=False
            )

        temp_file.replace(OUTPUT_FILE)

    except Exception:

        if temp_file.exists():
            temp_file.unlink()

        raise

    print("\nChunk database updated successfully!")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Saved at: {OUTPUT_FILE}")

    return all_chunks


# ==================================
# 6. FULL REBUILD (MIGRATION / MANUAL)
# ==================================

def process_all_documents():

    text_files = sorted(
        PROCESSED_DIR.rglob("*_cleaned.txt")
    )

    if not text_files:
        print("No cleaned documents found!")
        return

    print(
        f"Found {len(text_files)} cleaned documents."
    )

    update_chunks(
        changed_files=text_files,
        rebuild=True
    )


if __name__ == "__main__":

    process_all_documents()
