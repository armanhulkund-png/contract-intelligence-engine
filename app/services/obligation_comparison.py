
class ObligationComparisonService:

    def compare_obligations(
        self,
        groq_result: dict,
        gemini_result: dict
    ) -> dict:

        groq_obligations = groq_result.get("obligations", [])
        gemini_obligations = gemini_result.get("obligations", [])

        def normalize(obligation):
            return (
                obligation.get("obligation_type", "").lower().strip(),
                obligation.get("responsible_party", "").lower().strip(),
                obligation.get("source_clause", "").lower().strip()
            )

        groq_map = {
            normalize(item): item for item in groq_obligations
        }

        gemini_map = {
            normalize(item): item for item in gemini_obligations
        }

        groq_keys = set(groq_map)
        gemini_keys = set(gemini_map)

        shared_keys = groq_keys & gemini_keys

        return {
            "groq_count": len(groq_obligations),
            "gemini_count": len(gemini_obligations),

            "shared_obligations": [
                {
                    "groq": groq_map[key],
                    "gemini": gemini_map[key]
                }
                for key in sorted(shared_keys)
            ],

            "only_groq": [
                groq_map[key]
                for key in sorted(groq_keys - gemini_keys)
            ],

            "only_gemini": [
                gemini_map[key]
                for key in sorted(gemini_keys - groq_keys)
            ]
        }


obligation_comparison_service = ObligationComparisonService()
