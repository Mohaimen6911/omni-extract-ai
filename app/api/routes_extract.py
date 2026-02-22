from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.services.pdf_extractor import extract_text_from_pdf_bytes, pdf_to_page_images
from app.services.ocr_extractor import (
    extract_text_from_image_bytes,
    extract_text_from_multiple_images,
)
from app.services.ai_extractor import extract_resume_structured

router = APIRouter(tags=["extract"])

ALLOWED_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
}


@router.post("/extract")
async def extract_file(
    file: UploadFile = File(...),
    document_type: str = Form("raw")
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.content_type}"
        )

    content = await file.read()

    extracted_text = ""
    extraction_method = ""

    # PDF handling (text first, OCR fallback if scanned)
    if file.content_type == "application/pdf":
        try:
            extracted_text = extract_text_from_pdf_bytes(content)
            extraction_method = "pdf_text"
        except RuntimeError as e:
            raise HTTPException(status_code=500, detail=str(e))

        # OCR fallback for scanned PDFs
        if not extracted_text.strip():
            try:
                page_images = pdf_to_page_images(content, zoom=2.0)
                extracted_text = extract_text_from_multiple_images(page_images)
                extraction_method = "pdf_ocr_fallback"
            except RuntimeError as e:
                raise HTTPException(status_code=500, detail=str(e))

        if not extracted_text.strip():
            return {
                "filename": file.filename,
                "content_type": file.content_type,
                "size_bytes": len(content),
                "extraction_method": extraction_method or "pdf_text",
                "message": "No text detected in PDF (even after OCR fallback).",
                "extracted_text": ""
            }

    # Image handling (OCR)
    elif file.content_type in {"image/png", "image/jpeg", "image/jpg"}:
        try:
            extracted_text = extract_text_from_image_bytes(content)
            extraction_method = "image_ocr"
        except RuntimeError as e:
            raise HTTPException(status_code=500, detail=str(e))

    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # Raw mode
    if document_type == "raw":
        return {
            "filename": file.filename,
            "content_type": file.content_type,
            "size_bytes": len(content),
            "extraction_method": extraction_method,
            "message": "Raw text extracted successfully." if extracted_text else "No text detected.",
            "extracted_text": extracted_text[:4000]
        }

    # Resume AI mode
    if document_type == "resume":
        if not extracted_text.strip():
            return {
                "filename": file.filename,
                "content_type": file.content_type,
                "size_bytes": len(content),
                "extraction_method": extraction_method,
                "message": "No text detected, cannot run AI extraction.",
                "structured_data": None
            }

        try:
            structured = extract_resume_structured(extracted_text)
        except RuntimeError as e:
            raise HTTPException(status_code=500, detail=str(e))

        return {
            "filename": file.filename,
            "content_type": file.content_type,
            "size_bytes": len(content),
            "extraction_method": extraction_method,
            "message": "Resume structured extraction successful.",
            "structured_data": structured,
            "extracted_text_preview": extracted_text[:1000]
        }

    raise HTTPException(
        status_code=400,
        detail="Unsupported document_type. Use 'raw' or 'resume'."
    )