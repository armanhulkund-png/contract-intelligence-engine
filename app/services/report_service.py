
from app.services.analysis_schema import ContractAnalysis
from app.services.obligation_schema import ObligationExtraction
from app.services.report_schema import (
    ContractReport,
    ReportContractInfo,
    ReportObligation,
    ReportRisk,
)


class ReportService:

    def generate_report(
        self,
        contract_info: dict,
        analysis_result: dict,
        obligation_result: dict,
        ai_provider: str = "groq",
    ) -> dict:

        if not isinstance(contract_info, dict):
            raise ValueError("Contract information must be a dictionary.")

        if not isinstance(analysis_result, dict):
            raise ValueError("Analysis result must be a dictionary.")

        if not isinstance(obligation_result, dict):
            raise ValueError("Obligation result must be a dictionary.")

        # Validate incoming data using existing Pydantic schemas.
        validated_analysis = ContractAnalysis.model_validate(
            analysis_result
        )

        validated_obligations = ObligationExtraction.model_validate(
            obligation_result
        )

        analysis_result = validated_analysis.model_dump()
        obligation_result = validated_obligations.model_dump(
            mode="json"
        )

        # Get parties from the actual analysis schema.
        parties = analysis_result.get("parties", [])

        party_a = contract_info.get(
            "party_a",
            parties[0] if len(parties) > 0 else "Not specified",
        )

        party_b = contract_info.get(
            "party_b",
            parties[1] if len(parties) > 1 else "Not specified",
        )

        report_contract_info = ReportContractInfo(
            contract_name=contract_info.get(
                "contract_name", "Unknown Contract"
            ),
            party_a=party_a,
            party_b=party_b,
            contract_type=contract_info.get(
                "contract_type", "Not specified"
            ),
        )

        # Convert analyzed clauses into report clauses.
        clauses = analysis_result.get("clauses", [])

        key_clauses = [
            f"{clause['clause_type']}: {clause['summary']}"
            for clause in clauses
        ]

        risks = []

        for clause in clauses:
            if clause["risk_level"] in ("medium", "high"):
                risks.append(
                    ReportRisk(
                        risk_title=f"{clause['clause_type']} Risk",
                        description=clause["summary"],
                        risk_level=clause["risk_level"],
                        source_clause=clause["clause_text"],
                    )
                )

        # Potential risks have no severity in the source schema.
        # Medium means they need review, not AI-assessed severity.
        for potential_risk in analysis_result.get(
            "potential_risks", []
        ):
            risks.append(
                ReportRisk(
                    risk_title="Potential Contract Risk",
                    description=potential_risk,
                    risk_level="medium",
                    source_clause=(
                        "General contract analysis; "
                        "specific clause not identified"
                    ),
                )
            )

        missing_clauses = analysis_result.get(
            "missing_information", []
        )

        executive_summary = (
            f"The analysis identified {len(clauses)} clauses, "
            f"{len(risks)} risk findings, and "
            f"{len(missing_clauses)} missing information items."
        )

        # Convert validated obligations into report obligations.
        obligations = []

        for item in obligation_result.get("obligations", []):
            obligations.append(
                ReportObligation(
                    description=item["description"],
                    responsible_party=item["responsible_party"],
                    due_date=item.get("due_date"),
                    timing_description=item["timing_description"],
                    risk_level=item["risk_level"],
                )
            )

        # Build and validate the final report.
        report = ContractReport(
            contract_info=report_contract_info,
            executive_summary=executive_summary,
            key_clauses=key_clauses,
            risks=risks,
            missing_clauses=missing_clauses,
            recommendations=[],
            obligations=obligations,
            ai_provider=ai_provider,
        )

        return report.model_dump(mode="json")


report_service = ReportService()
