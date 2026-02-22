from io import BytesIO
from PIL import Image
import pytesseract

# Update this path if needed
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_image_bytes(image_bytes: bytes) -> str:
    """
    Extract text from an image (PNG/JPG) using Tesseract OCR.
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        text = pytesseract.image_to_string(image)
        return text.strip()
    except FileNotFoundError:
        raise RuntimeError(
            "Tesseract OCR is not installed or path is incorrect. "
            "Install Tesseract and update tesseract_cmd."
        )
    except Exception as e:
        raise RuntimeError(f"Image OCR extraction failed: {e}")


def extract_text_from_multiple_images(image_list: list[bytes]) -> str:
    """
    OCR multiple page images and combine into one text output.
    """
    pages_text = []
    for i, img_bytes in enumerate(image_list, start=1):
        page_text = extract_text_from_image_bytes(img_bytes)
        if page_text:
            pages_text.append(f"[Page {i}]\n{page_text}")
    return "\n\n".join(pages_text).strip()