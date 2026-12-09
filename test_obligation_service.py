
import pytest
from unittest.mock import patch

from app.services.obligation_service import ObligationService


service = ObligationService()


SAMPLE_CONTRACT = """
The client must pay the service provider within 15 days
of receiving an invoice.

The service provider must maintain confidentiality
for three years after termination.
"""


VALID_RESPONSE = """
{
    "contract_name": "Sample Service Agreement",
    "obligations": [
        {
            "obligation_type": "Payment",
            "description": "Client must pay the invoice.",
            "responsible_party": "Client",
            "due_date": null,
            "timing_description": "Within 15 days of receiving an invoice.",
            "source_clause": "Payment Terms",
            "risk_level": "medium"
        }
    ]
}
"""


def test_prompt_contains_contract():
    prompt = service.build_obligation_prompt(SAMPLE_CONTRACT)

    assert "15 days" in prompt
    assert "confidentiality" in prompt.lower()


def test_empty_contract_rejected():
    with pytest.raises(ValueError):
        service.build_obligation_prompt("")


def test_valid_json_parsed():
    result = service.parse_and_validate(VALID_RESPONSE)

    assert result["contract_name"] == "Sample Service Agreement"
    assert len(result["obligations"]) == 1


def test_invalid_json_rejected():
    with pytest.raises(ValueError):
        service.parse_and_validate("not valid json")


def test_invalid_schema_rejected():
    invalid_response = """
    {
        "contract_name": "Sample Agreement",
        "obligations": [
            {
                "obligation_type": "Payment",
                "description": "Client must pay.",
                "responsible_party": "Client",
                "due_date": null,
                "timing_description": "Within 15 days.",
                "source_clause": "Payment",
                "risk_level": "critical"
            }
        ]
    }
    """

    with pytest.raises(ValueError):
        service.parse_and_validate(invalid_response)


@patch("app.services.obligation_service.ai_service.generate_with_groq")
def test_groq_extraction(mock_groq):
    mock_groq.return_value = VALID_RESPONSE

    result = service.extract_with_groq(SAMPLE_CONTRACT)

    assert result["contract_name"] == "Sample Service Agreement"
    mock_groq.assert_called_once()


@patch("app.services.obligation_service.ai_service.generate_with_gemini")
def test_gemini_extraction(mock_gemini):
    mock_gemini.return_value = VALID_RESPONSE

    result = service.extract_with_gemini(SAMPLE_CONTRACT)

    assert len(result["obligations"]) == 1
    mock_gemini.assert_called_once()
