
import pytest
from pydantic import ValidationError

from app.services.obligation_schema import (
    ContractObligation,
    ObligationExtraction
)


def test_valid_obligation():
    obligation = ContractObligation(
        obligation_type="Payment",
        description="Client must pay the invoice.",
        responsible_party="Client",
        due_date="2026-12-20",
        timing_description="Within 15 days of receiving the invoice.",
        source_clause="Payment Terms",
        risk_level="medium"
    )

    assert obligation.obligation_type == "Payment"


def test_obligation_without_exact_date():
    obligation = ContractObligation(
        obligation_type="Payment",
        description="Client must pay within 15 days.",
        responsible_party="Client",
        due_date=None,
        timing_description="Within 15 days of receiving the invoice.",
        source_clause="Payment Terms",
        risk_level="low"
    )

    assert obligation.due_date is None


def test_invalid_risk_level():
    with pytest.raises(ValidationError):
        ContractObligation(
            obligation_type="Payment",
            description="Client must pay.",
            responsible_party="Client",
            due_date=None,
            timing_description="Within 15 days.",
            source_clause="Payment Terms",
            risk_level="critical"
        )


def test_valid_obligation_extraction():
    result = ObligationExtraction(
        contract_name="Service Agreement",
        obligations=[
            {
                "obligation_type": "Payment",
                "description": "Client must pay the invoice.",
                "responsible_party": "Client",
                "due_date": None,
                "timing_description": "Within 15 days.",
                "source_clause": "Payment Terms",
                "risk_level": "medium"
            }
        ]
    )

    assert len(result.obligations) == 1


def test_empty_contract_name_rejected():
    with pytest.raises(ValidationError):
        ObligationExtraction(
            contract_name="",
            obligations=[]
        )
