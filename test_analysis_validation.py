
import pytest

from app.services.contract_analyzer import ContractAnalyzer


def test_valid_response():
    response = """
    {
        "parties": ["ABC Technologies", "XYZ Solutions"],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Payment due within 15 days.",
                "summary": "Payment must be made within 15 days.",
                "risk_level": "low"
            }
        ],
        "potential_risks": [],
        "missing_information": []
    }
    """

    result = ContractAnalyzer.parse_and_validate(response)

    assert result["parties"] == [
        "ABC Technologies",
        "XYZ Solutions"
    ]
    assert result["clauses"][0]["risk_level"] == "low"


def test_invalid_json():
    response = "{invalid json}"

    with pytest.raises(ValueError, match="invalid JSON"):
        ContractAnalyzer.parse_and_validate(response)


def test_invalid_risk_level():
    response = """
    {
        "parties": [],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Payment due in 15 days.",
                "summary": "Payment terms.",
                "risk_level": "critical"
            }
        ],
        "potential_risks": [],
        "missing_information": []
    }
    """

    with pytest.raises(ValueError, match="schema validation"):
        ContractAnalyzer.parse_and_validate(response)


def test_empty_response():
    with pytest.raises(ValueError, match="empty response"):
        ContractAnalyzer.parse_and_validate("")


def test_missing_required_field():
    response = """
    {
        "parties": [],
        "clauses": [],
        "potential_risks": []
    }
    """

    with pytest.raises(ValueError, match="schema validation"):
        ContractAnalyzer.parse_and_validate(response)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
