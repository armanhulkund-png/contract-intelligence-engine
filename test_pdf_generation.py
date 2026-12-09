
from app.api.analysis import get_contract_text
from app.services.contract_analyzer import contract_analyzer
from app.services.obligation_service import obligation_service
from app.services.report_service import report_service
from app.services.pdf_service import pdf_report_service


DOCUMENT_ID = "4a9e7479-5c3a-45e7-b74d-de49030bb92f"


def main():
    document, contract_text = get_contract_text(DOCUMENT_ID)

    print("Running Groq contract analysis...")
    analysis = contract_analyzer.analyze_with_groq(contract_text)

    print("Extracting contract obligations...")
    obligations = obligation_service.extract_with_groq(contract_text)

    contract_info = {
        "contract_name": document["filename"],
        "contract_type": "Software Development Service Agreement",
        "party_a": "BluePeak Retail Solutions Pvt. Ltd.",
        "party_b": "Northstar Software Labs Pvt. Ltd.",
    }

    print("Generating structured report...")
    report = report_service.generate_report(
        contract_info=contract_info,
        analysis_result=analysis,
        obligation_result=obligations,
        ai_provider="groq",
    )

    print("Generating PDF...")
    pdf_path = pdf_report_service.generate_pdf(
        report,
        "reports/sample_contract_report.pdf",
    )

    print("\nPDF GENERATED SUCCESSFULLY")
    print("File:", pdf_path)


if __name__ == "__main__":
    main()
