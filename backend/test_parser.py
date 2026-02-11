"""
Test Document Parser
Run: python test_parser.py
"""

import sys
sys.path.append('app')

from services.document_parser import DocumentParser

# Test Aadhaar Card
print("=" * 50)
print("TEST 1: AADHAAR CARD")
print("=" * 50)

aadhaar_text = """
Government of India
AADHAAR
Name: RAJESH KUMAR
DOB: 15/08/1990
Gender: Male
1234 5678 9012
Address: 123 Main Street, Bangalore, Karnataka - 560001
"""

result = DocumentParser.parse_aadhaar(aadhaar_text)
print(result)
print()

# Test Marks Card
print("=" * 50)
print("TEST 2: MARKS CARD")
print("=" * 50)

marks_text = """
UNIVERSITY MARKS CARD
Register Number: 20CS001
Student Name: PRIYA SHARMA

Subject                    Marks
Mathematics                85/100
Physics                    78/100
Chemistry                  92/100
Computer Science           88/100

Total: 343
Percentage: 85.75%
"""

result = DocumentParser.parse_marks_card(marks_text)
print(result)
print()

# Test Auto-Detect
print("=" * 50)
print("TEST 3: AUTO-DETECT")
print("=" * 50)

auto_text = """
AADHAAR CARD
Name: AMIT PATEL
DOB: 20/05/1995
Male
5678 1234 9012
"""

result = DocumentParser.auto_detect_and_parse(auto_text)
print(result)
print()

# Test Caste Certificate
print("=" * 50)
print("TEST 4: CASTE CERTIFICATE")
print("=" * 50)

caste_text = """
CASTE CERTIFICATE
Certificate No: SC/2023/12345
Name: SURESH KUMAR
Caste: SC
Date: 15/01/2023
"""

result = DocumentParser.parse_caste_certificate(caste_text)
print(result)
print()

# Test Income Certificate
print("=" * 50)
print("TEST 5: INCOME CERTIFICATE")
print("=" * 50)

income_text = """
INCOME CERTIFICATE
Certificate No: INC/2023/67890
Name: RAMESH SHARMA
Annual Income: Rs. 2,50,000
Date: 20/02/2023
"""

result = DocumentParser.parse_income_certificate(income_text)
print(result)
print()

print("=" * 50)
print("ALL TESTS COMPLETED")
print("=" * 50)
