
import json
import hashlib
from pathlib import Path

from app.services.document_service import (
    extract_pdf_text,
    save_extracted_text,
    clean_extracted_text
)

from app.services.chunking_service import (
    get_document_id,
    update_chunks
)

from app.services.embedding_service import (
    update_vector_database
)


# ==================================
# 1. PROJECT PATHS
# ==================================

SOURCE_DIR = Path("data/source_documents")
PROCESSED_DIR = Path("data/processed_documents")

MANIFEST_FILE = Path("data/document_manifest.json")

# Skip corrupted duplicate PDF
SKIP_FILES = {"UG_Information_Bulletin_2026.pdf"}


# ==================================
# 2. FILE HASH
# ==================================

def calculate_file_hash(file_path):

    sha256 = hashlib.sha256()

    with Path(file_path).open("rb") as file:

        for block in iter(
            lambda: file.read(65536),
            b""
        ):
            sha256.update(block)

    return sha256.hexdigest()


# ==================================
# 3. DOCUMENT PATH HELPERS
# ==================================

def get_processed_paths(source_path):

    relative_path = source_path.relative_to(
        SOURCE_DIR
    )

    output_folder = (
        PROCESSED_DIR / relative_path.parent
    )

    raw_file = (
        output_folder /
        f"{source_path.stem}.txt"
    )

    cleaned_file = (
        output_folder /
        f"{source_path.stem}_cleaned.txt"
    )

    return raw_file, cleaned_file


def get_source_document_id(relative_path):

    relative_path = Path(relative_path)

    cleaned_file = (
        PROCESSED_DIR /
        relative_path.parent /
        f"{relative_path.stem}_cleaned.txt"
    )

    return get_document_id(cleaned_file)


# ==================================
# 4. MANIFEST MANAGEMENT
# ==================================

def load_manifest():

    if not MANIFEST_FILE.exists():

        return {
            "documents": {}
        }

    with MANIFEST_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        manifest = json.load(file)

    if not isinstance(
        manifest.get("documents"),
        dict
    ):
        raise ValueError(
            "Invalid document manifest format."
        )

    return manifest


def save_manifest(documents):

    MANIFEST_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    manifest = {
        "documents": documents
    }

    temp_file = MANIFEST_FILE.with_suffix(
        ".tmp"
    )

    with temp_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            manifest,
            file,
            indent=4,
            ensure_ascii=False
        )

    temp_file.replace(MANIFEST_FILE)


# ==================================
# 5. PROCESS ONE PDF
# ==================================

def process_pdf(pdf_path):

    raw_file, cleaned_file = get_processed_paths(
        pdf_path
    )

    # Create output folder if it does not exist
    raw_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    print(f"\nProcessing: {pdf_path.name}")

    data = extract_pdf_text(pdf_path)

    save_extracted_text(
        data,
        raw_file
    )

    clean_extracted_text(
        raw_file,
        cleaned_file
    )

    if not cleaned_file.exists():
        raise RuntimeError(
            f"Cleaned file was not created: {cleaned_file}"
        )

    if cleaned_file.stat().st_size == 0:
        raise RuntimeError(
            f"Cleaned file is empty: {cleaned_file}"
        )

    print(
        f"Pages processed: {data['processed_pages']}"
    )

    print("Status: SUCCESS")

    return cleaned_file


# ==================================
# 6. REMOVE DELETED DOCUMENT FILES
# ==================================

def remove_processed_files(relative_path):

    relative_path = Path(relative_path)

    output_folder = (
        PROCESSED_DIR / relative_path.parent
    )

    raw_file = (
        output_folder /
        f"{relative_path.stem}.txt"
    )

    cleaned_file = (
        output_folder /
        f"{relative_path.stem}_cleaned.txt"
    )

    for file_path in [raw_file, cleaned_file]:

        if file_path.exists():

            file_path.unlink()

            print(
                f"Removed processed file: {file_path}"
            )


# ==================================
# 7. MAIN DOCUMENT SYNCHRONIZATION
# ==================================

def main():

    print("\n==================================")
    print("SMART CAMPUS AI DOCUMENT SYNC")
    print("==================================")

    SOURCE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load previous manifest
    manifest = load_manifest()

    old_documents = manifest["documents"]

    initial_migration = not MANIFEST_FILE.exists()

    # Find all supported source PDFs
    pdf_files = sorted(
        pdf_path
        for pdf_path in SOURCE_DIR.rglob("*")
        if pdf_path.is_file()
        and pdf_path.suffix.lower() == ".pdf"
        and pdf_path.name not in SKIP_FILES
    )

    if not pdf_files and initial_migration:

        print("No PDF files found!")
        return

    print(
        f"\nTotal source PDFs: {len(pdf_files)}"
    )

    # ==================================
    # IDENTIFY CURRENT DOCUMENTS
    # ==================================

    current_documents = {}

    for pdf_path in pdf_files:

        relative_path = (
            pdf_path.relative_to(SOURCE_DIR)
            .as_posix()
        )

        file_hash = calculate_file_hash(
            pdf_path
        )

        document_id = get_source_document_id(
            relative_path
        )

        current_documents[relative_path] = {
            "sha256": file_hash,
            "document_id": document_id,
            "status": "completed"
        }

    # ==================================
    # IDENTIFY NEW / MODIFIED DOCUMENTS
    # ==================================

    changed_paths = []

    for relative_path, current_data in current_documents.items():

        old_data = old_documents.get(
            relative_path
        )

        pdf_path = SOURCE_DIR / relative_path

        raw_file, cleaned_file = get_processed_paths(
            pdf_path
        )

        processed_files_missing = (
            not raw_file.exists()
            or not cleaned_file.exists()
            or (
                cleaned_file.exists()
                and cleaned_file.stat().st_size == 0
            )
        )

        if (
            initial_migration
            or old_data is None
            or old_data.get("sha256") != current_data["sha256"]
            or old_data.get("status") != "completed"
            or processed_files_missing
        ):

            changed_paths.append(
                pdf_path
            )

    # ==================================
    # IDENTIFY DELETED DOCUMENTS
    # ==================================

    deleted_paths = [
        relative_path
        for relative_path in old_documents
        if relative_path not in current_documents
    ]

    print("\nDocument changes detected:")
    print("New / Modified:", len(changed_paths))
    print("Deleted:", len(deleted_paths))

    print(
        "Unchanged:",
        len(pdf_files) - len(changed_paths)
    )

    if initial_migration:
        print("\nInitial migration detected.")

    # ==================================
    # SKIP IF NOTHING CHANGED
    # ==================================

    if (
        not changed_paths
        and not deleted_paths
        and not initial_migration
    ):

        print("\nAll documents are already up to date.")
        return

    # ==================================
    # PROCESS NEW / MODIFIED PDFs
    # ==================================

    cleaned_files = []

    try:

        for pdf_path in changed_paths:

            cleaned_file = process_pdf(
                pdf_path
            )

            cleaned_files.append(
                cleaned_file
            )

    except Exception as error:

        print("\nPDF processing failed!")
        print("Error:", error)

        print(
            "Existing chunks and embeddings have not been updated."
        )

        return

    # ==================================
    # PREPARE DOCUMENT IDS
    # ==================================

    changed_document_ids = [
        get_document_id(file_path)
        for file_path in cleaned_files
    ]

    deleted_document_ids = [
        old_documents[path]["document_id"]
        for path in deleted_paths
    ]

    # ==================================
    # UPDATE CHUNKS
    # ==================================

    print("\nUpdating document chunks...")

    try:

        update_chunks(
            changed_files=cleaned_files,
            deleted_document_ids=deleted_document_ids,
            rebuild=initial_migration
        )

    except Exception as error:

        print("\nChunking failed!")
        print("Error:", error)

        print("Manifest was not updated.")

        return

    # ==================================
    # UPDATE VECTOR DATABASE
    # ==================================

    print("\nUpdating vector database...")

    try:

        update_vector_database(
            changed_document_ids=changed_document_ids,
            deleted_document_ids=deleted_document_ids,
            rebuild=initial_migration
        )

    except Exception as error:

        print("\nVector database update failed!")
        print("Error:", error)

        print(
            "Manifest was not updated. Run synchronization again."
        )

        return

    # ==================================
    # REMOVE DELETED PROCESSED FILES
    # ==================================

    try:

        for relative_path in deleted_paths:

            remove_processed_files(
                relative_path
            )

    except Exception as error:

        print("\nProcessed file cleanup failed!")
        print("Error:", error)

        print("Manifest was not updated.")

        return

    # ==================================
    # SAVE UPDATED MANIFEST
    # ==================================

    try:

        save_manifest(
            current_documents
        )

    except Exception as error:

        print("\nManifest update failed!")
        print("Error:", error)

        print(
            "Run synchronization again to retry."
        )

        return

    # ==================================
    # FINAL STATUS
    # ==================================

    print("\n==================================")
    print("DOCUMENT SYNCHRONIZATION COMPLETE")
    print("==================================")

    print(
        "New / Modified documents:",
        len(changed_paths)
    )

    print(
        "Deleted documents:",
        len(deleted_paths)
    )

    print(
        "Unchanged documents:",
        len(pdf_files) - len(changed_paths)
    )

    print(
        "Manifest saved at:",
        MANIFEST_FILE
    )


if __name__ == "__main__":

    main()
