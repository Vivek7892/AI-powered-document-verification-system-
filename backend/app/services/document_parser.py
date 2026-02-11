import re
from typing import Dict, Optional, List
from datetime import datetime

class DocumentParser:
    
    @staticmethod
    def parse_aadhaar(text: str) -> Dict:
        """Parse Aadhaar card and extract structured data"""
        data = {
            "document_type": "aadhaar",
            "uid_number": None,
            "name": None,
            "dob": None,
            "gender": None
        }
        
        # Extract UID/Aadhaar Number (12 digits)
        uid_patterns = [
            r'\b(\d{4}\s?\d{4}\s?\d{4})\b',
            r'(?:Aadhaar|UID|UIDAI)[\s:]*(\d{4}\s?\d{4}\s?\d{4})',
        ]
        for pattern in uid_patterns:
            match = re.search(pattern, text)
            if match:
                data["uid_number"] = match.group(1).replace(" ", "")
                break
        
        # Extract Name
        name_patterns = [
            r'(?:Name|नाम)[\s:]+([A-Z][A-Za-z\s]{2,40})',
            r'\n([A-Z][A-Z\s]{5,40})\n',  # All caps name
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).strip()
                # Filter out common non-name words
                if not any(word in name.upper() for word in ['GOVERNMENT', 'INDIA', 'AADHAAR', 'DOB', 'MALE', 'FEMALE']):
                    data["name"] = name
                    break
        
        # Extract Date of Birth
        dob_patterns = [
            r'(?:DOB|Date of Birth|Birth|जन्म)[\s:]*(\d{2}[/-]\d{2}[/-]\d{4})',
            r'(?:DOB|Date of Birth|Birth|जन्म)[\s:]*(\d{2}\s+\w+\s+\d{4})',
            r'\b(\d{2}[/-]\d{2}[/-]\d{4})\b',
        ]
        for pattern in dob_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data["dob"] = match.group(1).strip()
                break
        
        # Extract Gender
        gender_patterns = [
            r'\b(Male|Female|MALE|FEMALE|M|F|पुरुष|महिला)\b',
        ]
        for pattern in gender_patterns:
            match = re.search(pattern, text)
            if match:
                gender = match.group(1).upper()
                if gender in ['MALE', 'M', 'पुरुष']:
                    data["gender"] = "Male"
                elif gender in ['FEMALE', 'F', 'महिला']:
                    data["gender"] = "Female"
                break
        
        return data
    
    @staticmethod
    def parse_marks_card(text: str) -> Dict:
        """Parse marks card and extract structured data"""
        data = {
            "document_type": "marks_card",
            "register_number": None,
            "student_name": None,
            "marks": []
        }
        
        # Extract Register Number
        reg_patterns = [
            r'(?:Register|Registration|Reg|Roll)[\s\w]*(?:No|Number|#)[\s:]*([A-Z0-9]{5,20})',
            r'\b([0-9]{2}[A-Z]{2,3}[0-9]{3,5})\b',  # Common format: 20CS001
            r'(?:USN|SRN)[\s:]*([A-Z0-9]{10,15})',
        ]
        for pattern in reg_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data["register_number"] = match.group(1).strip()
                break
        
        # Extract Student Name
        name_patterns = [
            r'(?:Name|Student Name|Candidate)[\s:]+([A-Z][A-Za-z\s\.]{3,50})',
            r'(?:Name|Student)[\s:]+([A-Z\s\.]{5,50})',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up name
                name = re.sub(r'\s+', ' ', name)
                if len(name) > 3 and not any(word in name.upper() for word in ['MARKS', 'GRADE', 'TOTAL', 'UNIVERSITY']):
                    data["student_name"] = name
                    break
        
        # Extract Marks (Subject and Marks)
        marks_patterns = [
            r'([A-Za-z\s&]+)\s+(\d{1,3})\s*(?:/\s*(\d{2,3}))?',  # Subject Marks/Total
            r'([A-Z][A-Za-z\s]{3,30})\s+[:\-]\s*(\d{1,3})',
        ]
        
        marks_list = []
        lines = text.split('\n')
        
        for line in lines:
            # Look for subject and marks pattern
            match = re.search(r'([A-Za-z][A-Za-z\s&]{2,40})\s+(\d{1,3})\s*(?:/\s*(\d{2,3}))?', line)
            if match:
                subject = match.group(1).strip()
                marks_obtained = match.group(2)
                max_marks = match.group(3) if match.group(3) else "100"
                
                # Filter valid subjects
                if len(subject) > 2 and not any(word in subject.upper() for word in ['TOTAL', 'GRAND', 'PERCENTAGE', 'CGPA', 'SGPA']):
                    marks_list.append({
                        "subject": subject,
                        "marks_obtained": int(marks_obtained),
                        "max_marks": int(max_marks)
                    })
        
        data["marks"] = marks_list
        
        # Extract Total/Percentage if available
        total_match = re.search(r'(?:Total|Grand Total)[\s:]*(\d{2,4})', text, re.IGNORECASE)
        if total_match:
            data["total_marks"] = int(total_match.group(1))
        
        percentage_match = re.search(r'(?:Percentage|%)[\s:]*(\d{1,3}\.?\d{0,2})', text, re.IGNORECASE)
        if percentage_match:
            data["percentage"] = float(percentage_match.group(1))
        
        return data
    
    @staticmethod
    def parse_caste_certificate(text: str) -> Dict:
        """Parse caste certificate"""
        data = {
            "document_type": "caste_certificate",
            "certificate_number": None,
            "name": None,
            "caste": None,
            "issue_date": None
        }
        
        # Extract Certificate Number
        cert_patterns = [
            r'(?:Certificate|Cert)[\s\w]*(?:No|Number)[\s:]*([A-Z0-9/-]{5,20})',
            r'\b([A-Z]{2,4}[/-]\d{4,6})\b',
        ]
        for pattern in cert_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data["certificate_number"] = match.group(1).strip()
                break
        
        # Extract Name
        name_match = re.search(r'(?:Name|Applicant)[\s:]+([A-Z][A-Za-z\s]{3,50})', text, re.IGNORECASE)
        if name_match:
            data["name"] = name_match.group(1).strip()
        
        # Extract Caste
        caste_patterns = [
            r'(?:Caste|Category|Community)[\s:]+([A-Za-z\s]{2,30})',
            r'\b(SC|ST|OBC|General|EWS)\b',
        ]
        for pattern in caste_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data["caste"] = match.group(1).strip()
                break
        
        # Extract Issue Date
        date_match = re.search(r'(?:Date|Issued on)[\s:]*(\d{2}[/-]\d{2}[/-]\d{4})', text, re.IGNORECASE)
        if date_match:
            data["issue_date"] = date_match.group(1)
        
        return data
    
    @staticmethod
    def parse_income_certificate(text: str) -> Dict:
        """Parse income certificate"""
        data = {
            "document_type": "income_certificate",
            "certificate_number": None,
            "name": None,
            "annual_income": None,
            "issue_date": None
        }
        
        # Extract Certificate Number
        cert_match = re.search(r'(?:Certificate|Cert)[\s\w]*(?:No|Number)[\s:]*([A-Z0-9/-]{5,20})', text, re.IGNORECASE)
        if cert_match:
            data["certificate_number"] = cert_match.group(1).strip()
        
        # Extract Name
        name_match = re.search(r'(?:Name|Applicant)[\s:]+([A-Z][A-Za-z\s]{3,50})', text, re.IGNORECASE)
        if name_match:
            data["name"] = name_match.group(1).strip()
        
        # Extract Annual Income
        income_patterns = [
            r'(?:Annual Income|Income|Salary)[\s:]*(?:Rs\.?|INR|₹)?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'(?:Rs\.?|INR|₹)\s*(\d{1,3}(?:,\d{3})*)',
        ]
        for pattern in income_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                income = match.group(1).replace(',', '')
                data["annual_income"] = float(income)
                break
        
        # Extract Issue Date
        date_match = re.search(r'(?:Date|Issued on)[\s:]*(\d{2}[/-]\d{2}[/-]\d{4})', text, re.IGNORECASE)
        if date_match:
            data["issue_date"] = date_match.group(1)
        
        return data
    
    @staticmethod
    def auto_detect_and_parse(text: str) -> Dict:
        """Auto-detect document type and parse accordingly"""
        text_upper = text.upper()
        
        # Detect document type
        if 'AADHAAR' in text_upper or 'UIDAI' in text_upper or re.search(r'\d{4}\s?\d{4}\s?\d{4}', text):
            return DocumentParser.parse_aadhaar(text)
        elif 'MARKS' in text_upper or 'GRADE' in text_upper or 'REGISTER' in text_upper:
            return DocumentParser.parse_marks_card(text)
        elif 'CASTE' in text_upper or 'CATEGORY' in text_upper:
            return DocumentParser.parse_caste_certificate(text)
        elif 'INCOME' in text_upper or 'SALARY' in text_upper:
            return DocumentParser.parse_income_certificate(text)
        else:
            return {
                "document_type": "unknown",
                "error": "Could not detect document type",
                "raw_text": text[:500]
            }
