
from pathlib import Path
from io import BytesIO

import pymupdf
import pytesseract
from PIL import Image, ImageOps, ImageEnhance


# Tesseract executable location
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_pdf_text(pdf_path, max_pages=None):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    doc = pymupdf.open(str(pdf_path))

    total_pages = len(doc)
    pages_to_process = (
        min(max_pages, total_pages)
        if max_pages is not None
        else total_pages
    )

    extracted_pages = []

    try:
        for index in range(pages_to_process):
            page = doc[index]

            # First try normal text extraction
            text = page.get_text("text").strip()

            extraction_method = "direct"

            # If text is missing, use OCR
            if not text:
                # Render PDF page at higher resolution (approx. 288 DPI)
                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(4, 4),
                    colorspace=pymupdf.csGRAY,
                    alpha=False
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                )

                # Improve image contrast
                image = ImageOps.autocontrast(image)
                image = ImageEnhance.Contrast(image).enhance(1.5)

                # Perform OCR
                text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                    config="--psm 3"
                ).strip()

                extraction_method = "OCR"

            extracted_pages.append({
                "page_number": index + 1,
                "text": text,
                "method": extraction_method
            })

            print(
                f"Processed page {index + 1}/{pages_to_process} "
                f"| Method: {extraction_method} "
                f"| Characters: {len(text)}"
            )

    finally:
        doc.close()

    return {
        "filename": pdf_path.name,
        "total_pages": total_pages,
        "processed_pages": pages_to_process,
        "pages": extracted_pages
    }


def save_extracted_text(data, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        file.write(f"DOCUMENT: {data['filename']}\n")
        file.write(f"TOTAL PAGES: {data['total_pages']}\n")
        file.write("=" * 70 + "\n\n")

        for page in data["pages"]:
            file.write(f"\nPAGE {page['page_number']}\n")
            file.write(f"METHOD: {page['method']}\n")
            file.write("-" * 70 + "\n")
            file.write(page["text"])
            file.write("\n\n")

    print(f"\nText file saved: {output_path}")


import re


def clean_extracted_text(input_path, output_path):
    input_path = Path(input_path)
    output_path = Path(output_path)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    raw_text = input_path.read_text(encoding="utf-8")

    cleaned_pages = []

    # Split document into individual pages
    pages = re.findall(
        r"PAGE (\d+)\nMETHOD: \w+\n-+\n(.*?)(?=\nPAGE \d+\n|\Z)",
        raw_text,
        flags=re.DOTALL
    )

    for page_number, page_text in pages:

        # Normalize line endings
        page_text = page_text.replace("\r\n", "\n")

        # Remove excessive whitespace
        page_text = re.sub(r"[ \t]+", " ", page_text)

        # Remove lines containing only OCR noise symbols
        lines = page_text.splitlines()
        cleaned_lines = []

        for line in lines:
            line = line.strip()

            if not line:
                continue

            # Skip lines containing only symbols
            if re.fullmatch(r"[^a-zA-Z0-9]+", line):
                continue

            cleaned_lines.append(line)

        page_text = "\n".join(cleaned_lines)

        cleaned_pages.append(
            f"PAGE {page_number}\n"
            f"{page_text}"
        )

    # Save cleaned document
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        "\n\n".join(cleaned_pages),
        encoding="utf-8"
    )

    print(f"Cleaned document saved: {output_path}")
    print(f"Total pages cleaned: {len(cleaned_pages)}")

