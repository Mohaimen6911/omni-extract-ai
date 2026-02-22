import fitz  # PyMuPDF


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """
    Extract selectable text from a PDF.
    Returns empty string if no selectable text is found.
    """
    text_parts = []

    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            for page in doc:
                page_text = page.get_text("text")
                if page_text:
                    text_parts.append(page_text.strip())
    except Exception as e:
        raise RuntimeError(f"PDF extraction failed: {e}")

    return "\n\n".join(text_parts).strip()


def pdf_to_page_images(pdf_bytes: bytes, zoom: float = 2.0) -> list[bytes]:
    """
    Render each PDF page to PNG bytes (for OCR fallback).
    """
    image_bytes_list = []

    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            for page in doc:
                mat = fitz.Matrix(zoom, zoom)  # higher zoom = better OCR quality
                pix = page.get_pixmap(matrix=mat)
                image_bytes = pix.tobytes("png")
                image_bytes_list.append(image_bytes)
    except Exception as e:
        raise RuntimeError(f"PDF to image conversion failed: {e}")

    return image_bytes_list