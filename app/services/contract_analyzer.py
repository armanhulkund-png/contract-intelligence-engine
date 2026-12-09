
import json

from pydantic import ValidationError

from app.services.ai_service import ai_service
from app.services.analysis_schema import ContractAnalysis


class ContractAnalyzer:

    @staticmethod
    def build_analysis_prompt(contract_text: str) -> str:
        return f"""
You are a professional contract analysis assistant.

Analyze the contract text provided below.

Extract the following:
1. Contracting parties
2. Payment terms
3. Confidentiality clauses
4. Termination clauses
5. Liability clauses
6. Governing law

Also identify potential risks and missing information.

REQUIRED JSON STRUCTURE:

{{
    "parties": [],
    "clauses": [
        {{
            "clause_type": "Payment",
            "clause_text": "Relevant original contract text",
            "summary": "Simple explanation",
            "risk_level": "low"
        }}
    ],
    "potential_risks": [
        "Description of a potential risk"
    ],
    "missing_information": [
        "Description of missing information"
    ]
}}

STRICT OUTPUT RULES:

- Return ONLY valid JSON.
- Do not use Markdown code blocks.
- "parties" MUST be a list of strings.
- "clauses" MUST be a list of objects.
- Each clause MUST contain:
  clause_type, clause_text, summary, risk_level.
- "potential_risks" MUST be a list of plain strings.
- "missing_information" MUST be a list of plain strings.
- NEVER put dictionaries or objects inside potential_risks.
- NEVER put dictionaries or objects inside missing_information.
- risk_level MUST be exactly one of: low, medium, high.
- Do not add extra fields.
- Use empty lists when information is unavailable.
- Use only information found in the contract.
- Do not invent names, dates, amounts, or clauses.
- Include original relevant contract text when available.
- This is preliminary analysis, not legal advice.

IMPORTANT:
Follow the JSON structure exactly. Do not change the data types of any field.

CONTRACT TEXT:

{contract_text}
"""

    @staticmethod
    def parse_and_validate(response: str) -> dict:
        if not response or not response.strip():
            raise ValueError("AI returned an empty response.")

        try:
            data = json.loads(response)
            validated = ContractAnalysis.model_validate(data)
            return validated.model_dump()

        except json.JSONDecodeError as error:
            raise ValueError(
                "AI returned invalid JSON."
            ) from error

        except ValidationError as error:
            raise ValueError(
                f"AI response failed schema validation: {error}"
            ) from error

    @staticmethod
    def analyze_with_groq(contract_text: str) -> dict:
        if not contract_text or not contract_text.strip():
            raise ValueError("Contract text cannot be empty.")

        prompt = ContractAnalyzer.build_analysis_prompt(contract_text)
        response = ai_service.generate_with_groq(prompt)

        return ContractAnalyzer.parse_and_validate(response)

    @staticmethod
    def analyze_with_gemini(contract_text: str) -> dict:
        if not contract_text or not contract_text.strip():
            raise ValueError("Contract text cannot be empty.")

        prompt = ContractAnalyzer.build_analysis_prompt(contract_text)
        response = ai_service.generate_with_gemini(prompt)

        return ContractAnalyzer.parse_and_validate(response)

    @staticmethod
    def compare_analyses(
        groq_analysis: dict,
        gemini_analysis: dict
    ) -> dict:

        # Compare extracted clauses
        groq_clauses = {
            clause["clause_type"].strip().lower(): clause
            for clause in groq_analysis["clauses"]
        }

        gemini_clauses = {
            clause["clause_type"].strip().lower(): clause
            for clause in gemini_analysis["clauses"]
        }

        all_clause_types = sorted(
            set(groq_clauses) | set(gemini_clauses)
        )

        clause_comparison = []

        for clause_type in all_clause_types:
            groq_clause = groq_clauses.get(clause_type)
            gemini_clause = gemini_clauses.get(clause_type)

            clause_comparison.append({
                "clause_type": clause_type,
                "found_by_groq": groq_clause is not None,
                "found_by_gemini": gemini_clause is not None,
                "groq_risk_level": (
                    groq_clause["risk_level"]
                    if groq_clause else None
                ),
                "gemini_risk_level": (
                    gemini_clause["risk_level"]
                    if gemini_clause else None
                ),
                "risk_levels_match": (
                    groq_clause["risk_level"]
                    == gemini_clause["risk_level"]
                    if groq_clause and gemini_clause else False
                )
            })

        # Compare parties
        groq_parties = set(groq_analysis["parties"])
        gemini_parties = set(gemini_analysis["parties"])

        # Compare potential risks
        groq_risks = set(groq_analysis["potential_risks"])
        gemini_risks = set(gemini_analysis["potential_risks"])

        # Compare missing information
        groq_missing = set(groq_analysis["missing_information"])
        gemini_missing = set(gemini_analysis["missing_information"])

        return {
            "parties": {
                "shared": sorted(groq_parties & gemini_parties),
                "only_groq": sorted(groq_parties - gemini_parties),
                "only_gemini": sorted(gemini_parties - groq_parties)
            },

            "clauses": clause_comparison,

            "risk_comparison": {
                "groq_count": len(groq_risks),
                "gemini_count": len(gemini_risks),
                "shared": sorted(groq_risks & gemini_risks),
                "only_groq": sorted(groq_risks - gemini_risks),
                "only_gemini": sorted(gemini_risks - groq_risks)
            },

            "missing_information_comparison": {
                "groq_count": len(groq_missing),
                "gemini_count": len(gemini_missing),
                "shared": sorted(groq_missing & gemini_missing),
                "only_groq": sorted(groq_missing - gemini_missing),
                "only_gemini": sorted(gemini_missing - groq_missing)
            }
        }


contract_analyzer = ContractAnalyzer()
