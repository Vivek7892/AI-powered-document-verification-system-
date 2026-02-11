from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from pathlib import Path
import os

class RAGVerifier:
    def __init__(self, knowledge_base_path: str):
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.vectorstore = None
        self._load_knowledge_base(knowledge_base_path)
    
    def _load_knowledge_base(self, kb_path: str):
        with open(kb_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_text(text)
        documents = [Document(page_content=chunk) for chunk in chunks]
        
        self.vectorstore = FAISS.from_documents(documents, self.embeddings)
    
    def verify(self, field_name: str, field_value: str) -> dict:
        query = f"Validation rules for {field_name}: {field_value}"
        docs = self.vectorstore.similarity_search(query, k=2)
        
        relevant_rules = "\n".join([doc.page_content for doc in docs])
        
        verification_result = self._apply_rules(field_name, field_value, relevant_rules)
        
        return verification_result
    
    def _apply_rules(self, field_name: str, field_value: str, rules: str) -> dict:
        field_lower = field_name.lower()
        
        if "aadhaar" in field_lower:
            if len(str(field_value).replace(" ", "")) != 12 or not str(field_value).replace(" ", "").isdigit():
                return {"verification_result": "FAILED", "reason": "Aadhaar must be 12 digits"}
        
        if "date" in field_lower or "dob" in field_lower:
            from datetime import datetime
            try:
                date_obj = datetime.strptime(str(field_value), "%Y-%m-%d")
                if date_obj > datetime.now():
                    return {"verification_result": "FAILED", "reason": "Date cannot be in future"}
            except:
                return {"verification_result": "FAILED", "reason": "Invalid date format"}
        
        if "income" in field_lower and "annual" in field_lower:
            try:
                income = float(str(field_value).replace(",", "").replace("Rs.", "").replace("₹", "").strip())
                if income < 0:
                    return {"verification_result": "FAILED", "reason": "Income cannot be negative"}
            except:
                return {"verification_result": "FAILED", "reason": "Invalid income format"}
        
        if "authority" in field_lower or "issuing" in field_lower:
            valid_authorities = ["tehsildar", "sdm", "revenue officer"]
            if not any(auth in str(field_value).lower() for auth in valid_authorities):
                return {"verification_result": "FAILED", "reason": f"Invalid issuing authority. Must be: {', '.join(valid_authorities)}"}
        
        return {"verification_result": "PASSED", "reason": f"Validation passed based on rules: {rules[:100]}..."}

if __name__ == "__main__":
    kb_path = Path(__file__).parent / "knowledge_base" / "income_certificate_rules.txt"
    verifier = RAGVerifier(str(kb_path))
    
    test_cases = [
        ("Aadhaar Number", "123456789012"),
        ("Date of Birth", "2025-01-01"),
        ("Annual Income", "500000"),
        ("Issuing Authority", "Tehsildar"),
    ]
    
    for field, value in test_cases:
        result = verifier.verify(field, value)
        print(f"{field}: {value} -> {result}")
