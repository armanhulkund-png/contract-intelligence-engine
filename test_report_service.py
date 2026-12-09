
import pytest

from app.services.report_service import report_service


@pytest.fixture
def sample_contract_info():
    return {
        "contract_name": "Software Development Agreement",
        "contract_type": "Service Agreement",
    }


@pytest.fixture
def sample_analysis():
    return {
        "parties": [
            "BluePeak Retail Solutions Pvt. Ltd.",
            "Northstar Software Labs Pvt. Ltd.",
        ],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Client pays in three milestones.",
                "summary": "Payments are divided into three milestones.",
                "risk_level": "medium",
            },
            {
                "clause_type": "Confidentiality",
                "clause_text": "Confidentiality continues for three years.",
                "summary": "Confidentiality obligations continue for three years.",
                "risk_level": "low",
            },
            {
                "clause_type": "Intellectual Property",
                "clause_text": "IP transfers after full payment.",
                "summary": "IP ownership transfers after full payment.",
                "risk_level": "high",
            },
        ],
        "potential_risks": [
            "The liability limitation may need legal review."
        ],
        "missing_information": [
            "Detailed dispute resolution procedure."
        ],
    }


@pytest.fixture
def sample_obligations():
    return {
        "contract_name": "Software Development Agreement",
        "obligations": [
            {
                "obligation_type": "Payment",
                "description": "Pay the initial milestone.",
                "responsible_party": "Client",
                "due_date": None,
                "timing_description": "Upon signing.",
                "source_clause": "Payment clause.",
                "risk_level": "medium",
            },
            {
                "obligation_type": "Delivery",
                "description": "Deliver the completed software.",
                "responsible_party": "Service Provider",
                "due_date": None,
                "timing_description": "Within 12 weeks.",
                "source_clause": "Delivery clause.",
                "risk_level": "high",
            },
        ],
    }


def test_generate_complete_report(
    sample_contract_info,
    sample_analysis,
    sample_obligations,
):
    result = report_service.generate_report(
        sample_contract_info,
        sample_analysis,
        sample_obligations,
        ai_provider="groq",
    )

    assert result["contract_info"]["party_a"] == (
        "BluePeak Retail Solutions Pvt. Ltd."
    )
    assert result["contract_info"]["party_b"] == (
        "Northstar Software Labs Pvt. Ltd."
    )
    assert len(result["key_clauses"]) == 3
    assert len(result["risks"]) == 3
    assert len(result["obligations"]) == 2
    assert result["ai_provider"] == "groq"


def test_report_contains_missing_information(
    sample_contract_info,
    sample_analysis,
    sample_obligations,
):
    result = report_service.generate_report(
        sample_contract_info,
        sample_analysis,
        sample_obligations,
    )

    assert (
        "Detailed dispute resolution procedure."
        in result["missing_clauses"]
    )


def test_low_risk_clause_not_added_as_risk(
    sample_contract_info,
    sample_analysis,
    sample_obligations,
):
    result = report_service.generate_report(
        sample_contract_info,
        sample_analysis,
        sample_obligations,
    )

    risk_titles = [risk["risk_title"] for risk in result["risks"]]

    assert "Confidentiality Risk" not in risk_titles


def test_potential_risk_is_included(
    sample_contract_info,
    sample_analysis,
    sample_obligations,
):
    result = report_service.generate_report(
        sample_contract_info,
        sample_analysis,
        sample_obligations,
    )

    descriptions = [
        risk["description"] for risk in result["risks"]
    ]

    assert (
        "The liability limitation may need legal review."
        in descriptions
    )


def test_invalid_contract_info_rejected(
    sample_analysis,
    sample_obligations,
):
    with pytest.raises(ValueError):
        report_service.generate_report(
            "invalid",
            sample_analysis,
            sample_obligations,
        )


def test_invalid_risk_level_rejected(
    sample_contract_info,
    sample_obligations,
):
    invalid_analysis = {
        "parties": ["Company A", "Company B"],
        "clauses": [
            {
                "clause_type": "Payment",
                "clause_text": "Payment terms.",
                "summary": "Payment summary.",
                "risk_level": "critical",
            }
        ],
        "potential_risks": [],
        "missing_information": [],
    }

    with pytest.raises(ValueError):
        report_service.generate_report(
            sample_contract_info,
            invalid_analysis,
            sample_obligations,
        )
