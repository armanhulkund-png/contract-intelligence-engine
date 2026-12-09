
import pytest
from unittest.mock import patch

from app.services.contract_comparison_service import (
    contract_comparison_service
)
from app.services.ai_service import ai_service


VALID_RESPONSE = """
{
    "overall_summary": "The contracts have different payment terms.",
    "differences": [
        {
            "category": "Payment Terms",
            "contract_a_clause": "Payment within 15 days.",
            "contract_b_clause": "Payment within 30 days.",
            "difference": "Contract B allows an additional 15 days.",
            "risk_impact": "Contract A requires faster payment.",
            "risk_level": "medium"
        }
    ],
    "clauses_missing_from_a": [],
    "clauses_missing_from_b": [],
    "recommendations": [
        "Agree on a consistent payment deadline."
    ]
}
"""


def test_prompt_contains_both_contracts():
    prompt = contract_comparison_service.build_comparison_prompt(
        "Contract A payment within 15 days.",
        "Contract B payment within 30 days."
    )

    assert "Contract A payment within 15 days." in prompt
    assert "Contract B payment within 30 days." in prompt


def test_prompt_rejects_empty_contract():
    with pytest.raises(ValueError):
        contract_comparison_service.build_comparison_prompt(
            "",
            "Contract B text"
        )


def test_parse_and_validate_accepts_valid_json():
    result = contract_comparison_service.parse_and_validate(
        VALID_RESPONSE
    )

    assert result["overall_summary"] == (
        "The contracts have different payment terms."
    )
    assert len(result["differences"]) == 1


def test_parse_and_validate_rejects_invalid_json():
    with pytest.raises(ValueError):
        contract_comparison_service.parse_and_validate(
            "This is not valid JSON"
        )


def test_groq_comparison():
    with patch.object(
        ai_service,
        "generate_with_groq",
        return_value=VALID_RESPONSE
    ) as mock_groq:

        result = contract_comparison_service.compare_with_groq(
            "Contract A text",
            "Contract B text"
        )

        assert result["overall_summary"]
        mock_groq.assert_called_once()


def test_gemini_comparison():
    with patch.object(
        ai_service,
        "generate_with_gemini",
        return_value=VALID_RESPONSE
    ) as mock_gemini:

        result = contract_comparison_service.compare_with_gemini(
            "Contract A text",
            "Contract B text"
        )

        assert result["overall_summary"]
        mock_gemini.assert_called_once()
