import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import re
from typing import Dict, Optional
import os
from services.document_parser import DocumentParser

# Configure Tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class OCRService:
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF using PyMuPDF"""
        text = ""
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        except Exception as e:
            raise Exception(f"PDF extraction failed: {str(e)}")
        return text
    
    @staticmethod
    def extract_text_from_image(file_path: str) -> str:
        """Extract text from image using Tesseract OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
        except Exception as e:
            raise Exception(f"Image OCR failed: {str(e)}")
        return text
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract text based on file type"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return OCRService.extract_text_from_pdf(file_path)
        elif ext in ['.jpg', '.jpeg', '.png']:
            return OCRService.extract_text_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    @staticmethod
    def extract_name(text: str) -> Optional[str]:
        """Extract name from text"""
        patterns = [
            r'Name[:\s]+([A-Z][a-zA-Z\s]+)',
            r'Full Name[:\s]+([A-Z][a-zA-Z\s]+)',
            r'Name of Holder[:\s]+([A-Z][a-zA-Z\s]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    @staticmethod
    def extract_dob(text: str) -> Optional[str]:
        """Extract date of birth from text"""
        patterns = [
            r'DOB[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',
            r'Date of Birth[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',
            r'Birth Date[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',
            r'(\d{2}[/-]\d{2}[/-]\d{4})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    @staticmethod
    def extract_document_number(text: str) -> Optional[str]:
        """Extract document number from text"""
        patterns = [
            r'Aadhaar[:\s]+(\d{4}\s?\d{4}\s?\d{4})',
            r'Document No[:\s]+([A-Z0-9]+)',
            r'ID[:\s]+([A-Z0-9]+)',
            r'Number[:\s]+([A-Z0-9]+)',
            r'(\d{4}\s?\d{4}\s?\d{4})',  # Aadhaar pattern
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    @staticmethod
    def extract_address(text: str) -> Optional[str]:
        """Extract address from text"""
        patterns = [
            r'Address[:\s]+([A-Za-z0-9\s,.-]+(?:\n[A-Za-z0-9\s,.-]+)*)',
            r'Permanent Address[:\s]+([A-Za-z0-9\s,.-]+(?:\n[A-Za-z0-9\s,.-]+)*)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                address = match.group(1).strip()
                # Clean up address (take first 200 chars)
                return address[:200].strip()
        return None
    
    @staticmethod
    def extract_document_info(file_path: str) -> Dict[str, Optional[str]]:
        """Extract all document information"""
        # Extract text
        text = OCRService.extract_text(file_path)
        
        # Parse document using DocumentParser
        parsed_data = DocumentParser.auto_detect_and_parse(text)
        
        # Extract fields (legacy support)
        return {
            "raw_text": text,
            "name": OCRService.extract_name(text),
            "date_of_birth": OCRService.extract_dob(text),
            "document_number": OCRService.extract_document_number(text),
            "address": OCRService.extract_address(text),
            "parsed_data": parsed_data  # Structured data
        }
