from rag_verifier import RAGVerifier
from pathlib import Path

# Initialize RAG verifier
kb_path = Path(__file__).parent / "knowledge_base" / "income_certificate_rules.txt"
verifier = RAGVerifier(str(kb_path))

# Example: Verify extracted document data
extracted_data = {
    "certificate_number": "INC/2023/67890",
    "applicant_name": "Rajesh Kumar",
    "annual_income": "750000",
    "issuing_authority": "Tehsildar",
    "issue_date": "2024-01-15",
    "aadhaar_number": "123456789012"
}

print("Document Verification Results:")
print("=" * 50)

for field, value in extracted_data.items():
    result = verifier.verify(field, value)
    status = "✓" if result["verification_result"] == "PASSED" else "✗"
    print(f"{status} {field}: {value}")
    print(f"  Result: {result['verification_result']}")
    print(f"  Reason: {result['reason']}\n")
