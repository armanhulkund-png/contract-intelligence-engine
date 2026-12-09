
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.document_store import DocumentStore
from app.services.document_processor import DocumentProcessor


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

document_store = DocumentStore()

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit."
        )

    document_id = str(uuid4())
    saved_path = UPLOAD_DIR / f"{document_id}{extension}"

    try:
        saved_path.write_bytes(content)

        extracted_text = DocumentProcessor.extract_text(
            str(saved_path)
        )

        if not extracted_text.strip():
            saved_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=422,
                detail="No readable text found in the document."
            )

        # Create document metadata
        document_data = {
            "document_id": document_id,
            "filename": file.filename,
            "file_type": extension,
            "text_length": len(extracted_text),
            "file_path": str(saved_path)
        }

        # Save metadata to JSON storage
        document_store.save_document(document_data)

        return {
            "document_id": document_id,
            "filename": file.filename,
            "file_type": extension,
            "text_length": len(extracted_text),
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception as exc:
        saved_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail=f"Could not process document: {str(exc)}"
        )

    finally:
        await file.close()

@router.get("/{document_id}")
async def get_document(document_id: str):

    document = document_store.get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document

@router.get("/")
async def list_documents():

    documents = document_store.list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }

@router.delete("/{document_id}")
async def delete_document(document_id: str):

    document = document_store.get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Delete the uploaded file
    file_path = Path(document["file_path"])
    file_path.unlink(missing_ok=True)

    # Delete its metadata
    document_store.delete_document(document_id)

    return {
        "message": "Document deleted successfully.",
        "document_id": document_id
    }
