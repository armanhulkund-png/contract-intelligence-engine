
import json

from app.services.contract_analyzer import contract_analyzer


sample_contract = """
SERVICE AGREEMENT

This agreement is between ABC Technologies Pvt Ltd
and XYZ Solutions Pvt Ltd.

1. PAYMENT
XYZ Solutions shall pay ABC Technologies
INR 50,000 per month.
Payment must be completed within 15 days
of receiving the invoice.

2. CONFIDENTIALITY
Both parties must keep all business information
confidential and must not disclose it to third parties
without written permission.

3. TERMINATION
Either party may terminate this agreement
by providing 30 days written notice.

4. LIABILITY
Neither party shall be responsible for indirect
or consequential damages.

5. GOVERNING LAW
This agreement shall be governed by the laws of India.
"""


print("\n========== GROQ CONTRACT ANALYSIS ==========")

try:
    groq_result = contract_analyzer.analyze_with_groq(
        sample_contract
    )

    print(json.dumps(groq_result, indent=4))
    print("\nGroq contract analysis: SUCCESS")

except Exception as error:
    print("\nGroq contract analysis: FAILED")
    print(type(error).__name__, str(error))


print("\n========== GEMINI CONTRACT ANALYSIS ==========")

try:
    gemini_result = contract_analyzer.analyze_with_gemini(
        sample_contract
    )

    print(json.dumps(gemini_result, indent=4))
    print("\nGemini contract analysis: SUCCESS")

except Exception as error:
    print("\nGemini contract analysis: FAILED")
    print(type(error).__name__, str(error))
