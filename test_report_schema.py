
import pytest
from pydantic import ValidationError

from app.services.report_schema import (
    ContractReport,
    ReportContractInfo,
    ReportObligation,
    ReportRisk,
)


def test_valid_contract_info():
    info = ReportContractInfo(
        contract_name="Service Agreement",
        party_a="Company A",
        party_b="Company B",
        contract_type="Service Agreement",
    )

    assert info.party_a == "Company A"


def test_valid_report_risk():
    risk = ReportRisk(
        risk_title="Payment Risk",
        description="Payment terms are unclear.",
        risk_level="high",
        source_clause="Payment Clause",
    )

    assert risk.risk_level == "high"


def test_invalid_risk_level():
    with pytest.raises(ValidationError):
        ReportRisk(
            risk_title="Payment Risk",
            description="Payment terms are unclear.",
            risk_level="critical",
            source_clause="Payment Clause",
        )


def test_valid_report_obligation():
    obligation = ReportObligation(
        description="Deliver the software",
        responsible_party="Company A",
        due_date=None,
        timing_description="Within 12 weeks",
        risk_level="medium",
    )

    assert obligation.due_date is None


def test_complete_contract_report():
    report = ContractReport(
        contract_info={
            "contract_name": "Service Agreement",
            "party_a": "Company A",
            "party_b": "Company B",
            "contract_type": "Service Agreement",
        },
        executive_summary="This contract covers software development services.",
        key_clauses=["Payment", "Confidentiality"],
        risks=[
            {
                "risk_title": "Payment Risk",
                "description": "Payment obligations should be verified.",
                "risk_level": "medium",
                "source_clause": "Payment Clause",
            }
        ],
        missing_clauses=["Dispute resolution"],
        recommendations=["Clarify dispute resolution terms."],
        obligations=[
            {
                "description": "Deliver the software",
                "responsible_party": "Company A",
                "due_date": None,
                "timing_description": "Within 12 weeks",
                "risk_level": "medium",
            }
        ],
        ai_provider="groq",
    )

    assert report.ai_provider == "groq"
    assert len(report.risks) == 1
    assert len(report.obligations) == 1


def test_empty_executive_summary_rejected():
    with pytest.raises(ValidationError):
        ContractReport(
            contract_info={
                "contract_name": "Service Agreement",
                "party_a": "Company A",
                "party_b": "Company B",
                "contract_type": "Service Agreement",
            },
            executive_summary="",
            key_clauses=[],
            risks=[],
            missing_clauses=[],
            recommendations=[],
            obligations=[],
            ai_provider="groq",
        )
