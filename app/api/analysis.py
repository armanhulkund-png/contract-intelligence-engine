
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.document_store import DocumentStore
from app.services.document_processor import DocumentProcessor
from app.services.contract_analyzer import contract_analyzer
from app.services.embedding_service import embedding_service
from app.services.vector_store import vector_store
from app.services.qa_service import qa_service
from app.services.contract_comparison_service import contract_comparison_service
from app.services.obligation_service import obligation_service
from app.services.obligation_comparison import obligation_comparison_service
from app.services.report_service import report_service
from app.services.pdf_service import pdf_report_service


router = APIRouter(
    prefix="/analysis",
    tags=["Contract Analysis"]
)

document_store = DocumentStore()


# ==========================================
# REQUEST MODELS
# ==========================================

class AnalysisRequest(BaseModel):
    document_id: str
    provider: str = "groq"


class ComparisonRequest(BaseModel):
    document_id: str


class ContractPairComparisonRequest(BaseModel):
    contract_a_id: str
    contract_b_id: str
    provider: str = "groq"


class IndexRequest(BaseModel):
    document_id: str


class QuestionRequest(BaseModel):
    document_id: str
    question: str
    provider: str = "groq"
    top_k: int = 3


class ObligationRequest(BaseModel):
    document_id: str
    provider: str = "groq"


class ReportRequest(BaseModel):
    document_id: str
    provider: str = "groq"


# ==========================================
# COMMON DOCUMENT TEXT EXTRACTION
# ==========================================

def get_contract_text(document_id: str):

    document = document_store.get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document["file_path"])

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Uploaded document file not found."
        )

    contract_text = DocumentProcessor.extract_text(
        str(file_path)
    )

    if not contract_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text found in the contract."
        )

    return document, contract_text


# ==========================================
# SINGLE CONTRACT ANALYSIS
# ==========================================

@router.post("/analyze")
async def analyze_contract(request: AnalysisRequest):

    provider = request.provider.lower().strip()

    if provider not in ["groq", "gemini"]:
        raise HTTPException(
            status_code=400,
            detail="Provider must be either 'groq' or 'gemini'."
        )

    try:
        document, contract_text = get_contract_text(
            request.document_id
        )

        if provider == "groq":
            analysis = contract_analyzer.analyze_with_groq(
                contract_text
            )
        else:
            analysis = contract_analyzer.analyze_with_gemini(
                contract_text
            )

        return {
            "document_id": request.document_id,
            "filename": document["filename"],
            "provider": provider,
            "analysis": analysis
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Contract analysis failed: {str(exc)}"
        )


# ==========================================
# SAME CONTRACT: GROQ VS GEMINI
# ==========================================

@router.post("/compare")
async def compare_contract_analysis(
    request: ComparisonRequest
):

    try:
        document, contract_text = get_contract_text(
            request.document_id
        )

        groq_analysis = contract_analyzer.analyze_with_groq(
            contract_text
        )

        gemini_analysis = contract_analyzer.analyze_with_gemini(
            contract_text
        )

        comparison = contract_analyzer.compare_analyses(
            groq_analysis,
            gemini_analysis
        )

        return {
            "document_id": request.document_id,
            "filename": document["filename"],
            "groq_analysis": groq_analysis,
            "gemini_analysis": gemini_analysis,
            "comparison": comparison
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Contract comparison failed: {str(exc)}"
        )


# ==========================================
# CONTRACT INDEXING FOR RAG
# ==========================================

@router.post("/index")
async def index_contract(request: IndexRequest):

    try:
        document, contract_text = get_contract_text(
            request.document_id
        )

        chunks = DocumentProcessor.split_text(contract_text)

        embeddings = [
            embedding_service.generate_embedding(chunk)
            for chunk in chunks
        ]

        saved_chunks = vector_store.save_chunks(
            request.document_id,
            chunks,
            embeddings
        )

        return {
            "document_id": request.document_id,
            "filename": document["filename"],
            "chunks_created": len(saved_chunks),
            "message": "Contract indexed successfully."
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Contract indexing failed: {str(exc)}"
        )


# ==========================================
# CONTRACT QUESTION ANSWERING
# ==========================================

@router.post("/ask")
async def ask_contract_question(request: QuestionRequest):

    try:
        result = qa_service.answer_question(
            document_id=request.document_id,
            question=request.question,
            provider=request.provider,
            top_k=request.top_k
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Question answering failed: {str(exc)}"
        )


# ==========================================
# TWO DIFFERENT CONTRACTS COMPARISON
# ==========================================

@router.post("/compare-contracts")
async def compare_two_contracts(
    request: ContractPairComparisonRequest
):

    if request.contract_a_id == request.contract_b_id:
        raise HTTPException(
            status_code=400,
            detail="Please provide two different contract IDs."
        )

    provider = request.provider.lower().strip()

    if provider not in ["groq", "gemini"]:
        raise HTTPException(
            status_code=400,
            detail="Provider must be either 'groq' or 'gemini'."
        )

    try:
        document_a, contract_a_text = get_contract_text(
            request.contract_a_id
        )

        document_b, contract_b_text = get_contract_text(
            request.contract_b_id
        )

        if provider == "groq":
            comparison = contract_comparison_service.compare_with_groq(
                contract_a_text,
                contract_b_text
            )
        else:
            comparison = contract_comparison_service.compare_with_gemini(
                contract_a_text,
                contract_b_text
            )

        return {
            "contract_a": {
                "document_id": request.contract_a_id,
                "filename": document_a["filename"]
            },
            "contract_b": {
                "document_id": request.contract_b_id,
                "filename": document_b["filename"]
            },
            "provider": provider,
            "comparison": comparison
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Two-contract comparison failed: {str(exc)}"
        )


# ==========================================
# CONTRACT OBLIGATION EXTRACTION
# ==========================================

@router.post("/obligations")
def extract_obligations(request: ObligationRequest):

    provider = request.provider.lower().strip()

    if provider not in ["groq", "gemini", "compare"]:
        raise HTTPException(
            status_code=400,
            detail="Provider must be groq, gemini, or compare."
        )

    try:
        document, contract_text = get_contract_text(
            request.document_id
        )

        if provider == "groq":
            result = obligation_service.extract_with_groq(
                contract_text
            )

            return {
                "document_id": request.document_id,
                "filename": document["filename"],
                "provider": "groq",
                "result": result
            }

        if provider == "gemini":
            result = obligation_service.extract_with_gemini(
                contract_text
            )

            return {
                "document_id": request.document_id,
                "filename": document["filename"],
                "provider": "gemini",
                "result": result
            }

        groq_result = obligation_service.extract_with_groq(
            contract_text
        )

        gemini_result = obligation_service.extract_with_gemini(
            contract_text
        )

        comparison = obligation_comparison_service.compare_obligations(
            groq_result,
            gemini_result
        )

        return {
            "document_id": request.document_id,
            "filename": document["filename"],
            "provider": "compare",
            "groq_result": groq_result,
            "gemini_result": gemini_result,
            "comparison": comparison
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Obligation extraction failed: {str(exc)}"
        )


# ==========================================
# CONTRACT REPORT GENERATION AND PDF DOWNLOAD
# ==========================================

@router.post("/report")
def generate_contract_report(request: ReportRequest):

    provider = request.provider.lower().strip()

    if provider not in ["groq", "gemini"]:
        raise HTTPException(
            status_code=400,
            detail="Provider must be either 'groq' or 'gemini'."
        )

    try:
        document, contract_text = get_contract_text(
            request.document_id
        )

        if provider == "groq":
            analysis = contract_analyzer.analyze_with_groq(
                contract_text
            )

            obligations = obligation_service.extract_with_groq(
                contract_text
            )
        else:
            analysis = contract_analyzer.analyze_with_gemini(
                contract_text
            )

            obligations = obligation_service.extract_with_gemini(
                contract_text
            )

        contract_info = {
            "contract_name": document["filename"],
            "contract_type": "Not specified"
        }

        report = report_service.generate_report(
            contract_info=contract_info,
            analysis_result=analysis,
            obligation_result=obligations,
            ai_provider=provider
        )

        output_path = (
            f"reports/{uuid4().hex}_contract_report.pdf"
        )

        pdf_path = pdf_report_service.generate_pdf(
            report_data=report,
            output_path=output_path
        )

        return FileResponse(
            path=pdf_path,
            media_type="application/pdf",
            filename=f"{Path(document['filename']).stem}_report.pdf"
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Report generation failed: {str(exc)}"
        )
