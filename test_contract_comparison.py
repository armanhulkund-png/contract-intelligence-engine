
from app.services.contract_analyzer import ContractAnalyzer


def test_compare_analyses():

    groq_analysis = {
        "parties": ["Company A", "Company B"],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Payment within 15 days.",
                "summary": "Payment is due within 15 days.",
                "risk_level": "low"
            }
        ],
        "potential_risks": [
            "No force majeure clause."
        ],
        "missing_information": [
            "Effective date is unclear."
        ]
    }

    gemini_analysis = {
        "parties": ["Company A", "Company B"],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Payment within 15 days.",
                "summary": "Payment is due within 15 days.",
                "risk_level": "medium"
            }
        ],
        "potential_risks": [
            "No force majeure clause.",
            "No dispute resolution clause."
        ],
        "missing_information": [
            "Effective date is unclear."
        ]
    }

    result = ContractAnalyzer.compare_analyses(
        groq_analysis,
        gemini_analysis
    )

    assert result["parties"]["shared"] == [
        "Company A",
        "Company B"
    ]

    assert result["clauses"][0]["risk_levels_match"] is False

    assert result["clauses"][0]["groq_risk_level"] == "low"

    assert result["clauses"][0]["gemini_risk_level"] == "medium"

    assert result["risk_comparison"]["groq_count"] == 1

    assert result["risk_comparison"]["gemini_count"] == 2

    assert result["risk_comparison"]["shared"] == [
        "No force majeure clause."
    ]

    assert result["missing_information_comparison"]["shared"] == [
        "Effective date is unclear."
    ]
