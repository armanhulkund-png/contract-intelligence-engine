
from app.services.obligation_comparison import (
    ObligationComparisonService
)


service = ObligationComparisonService()


def make_obligation(obligation_type, party, clause):
    return {
        "obligation_type": obligation_type,
        "description": "Sample obligation",
        "responsible_party": party,
        "due_date": None,
        "timing_description": "Within the specified period",
        "source_clause": clause,
        "risk_level": "medium"
    }


def test_shared_obligations():

    groq = {
        "obligations": [
            make_obligation("Payment", "Client", "Clause 2")
        ]
    }

    gemini = {
        "obligations": [
            make_obligation("Payment", "Client", "Clause 2")
        ]
    }

    result = service.compare_obligations(groq, gemini)

    assert len(result["shared_obligations"]) == 1
    assert result["only_groq"] == []
    assert result["only_gemini"] == []


def test_groq_only_obligation():

    groq = {
        "obligations": [
            make_obligation("Intellectual Property", "Provider", "Clause 7")
        ]
    }

    gemini = {"obligations": []}

    result = service.compare_obligations(groq, gemini)

    assert len(result["only_groq"]) == 1


def test_gemini_only_obligation():

    groq = {"obligations": []}

    gemini = {
        "obligations": [
            make_obligation("Delivery", "Provider", "Clause 8")
        ]
    }

    result = service.compare_obligations(groq, gemini)

    assert len(result["only_gemini"]) == 1


def test_comparison_counts():

    groq = {
        "obligations": [
            make_obligation("Payment", "Client", "Clause 2"),
            make_obligation("Delivery", "Provider", "Clause 8")
        ]
    }

    gemini = {
        "obligations": [
            make_obligation("Payment", "Client", "Clause 2")
        ]
    }

    result = service.compare_obligations(groq, gemini)

    assert result["groq_count"] == 2
    assert result["gemini_count"] == 1


def test_normalizes_case_and_whitespace():

    groq = {
        "obligations": [
            make_obligation(" Payment ", "Client", "Clause 2")
        ]
    }

    gemini = {
        "obligations": [
            make_obligation("payment", "client", "clause 2")
        ]
    }

    result = service.compare_obligations(groq, gemini)

    assert len(result["shared_obligations"]) == 1
