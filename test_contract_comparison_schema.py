
import pytest

from pydantic import ValidationError

from app.services.contract_comparison_schema import (
    ClauseDifference,
    ContractComparison
)


def test_valid_clause_difference():
    difference = ClauseDifference(
        category="Payment Terms",
        contract_a_clause="Payment within 30 days.",
        contract_b_clause="Payment within 15 days.",
        difference="Payment period reduced from 30 to 15 days.",
        risk_impact="The client has less time to make payment.",
        risk_level="medium"
    )

    assert difference.risk_level == "medium"


def test_invalid_risk_level():
    with pytest.raises(ValidationError):
        ClauseDifference(
            category="Payment Terms",
            contract_a_clause="Payment within 30 days.",
            contract_b_clause="Payment within 15 days.",
            difference="Payment period changed.",
            risk_impact="Shorter payment period.",
            risk_level="critical"
        )


def test_valid_contract_comparison():
    comparison = ContractComparison(
        overall_summary="The new contract has a shorter payment period.",
        differences=[],
        clauses_missing_from_a=[],
        clauses_missing_from_b=["Data Protection"],
        recommendations=["Review the new data protection clause."]
    )

    assert len(comparison.clauses_missing_from_b) == 1


def test_empty_summary_is_rejected():
    with pytest.raises(ValidationError):
        ContractComparison(
            overall_summary="",
            differences=[],
            clauses_missing_from_a=[],
            clauses_missing_from_b=[],
            recommendations=[]
        )
