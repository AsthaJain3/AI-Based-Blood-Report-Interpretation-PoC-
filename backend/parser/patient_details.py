import re
from typing import Optional
from models.schema import PatientDetails

def parse_patient_details(text: str) -> PatientDetails:
    """
    Extracts patient details (Name, Age, Gender, Date) from raw report text using regex.
    """
    details = PatientDetails()
    
    # Common Regex Patterns
    # Name patterns: "Name:", "Patient Name:", "Name of Patient:", etc.
    name_match = re.search(r"(?i)(?:Name|Patient\s*Name|Name\s*of\s*Patient)\s*[:\-\.]+\s*([A-Za-z\s\.]+?)(?=\n|Age|Gender|Sex|Ref|Dr)", text)
    if name_match:
        details.name = name_match.group(1).strip()
    
    # Age patterns: "Age:", "Age / Sex:", "Age/Gender:"
    # Extracts "25 Y" or "25 Years"
    age_match = re.search(r"(?i)(?:Age)\s*[:\-\.]+\s*(\d{1,3}\s*[Yy]?[a-z]*)", text)
    if not age_match:
         age_match = re.search(r"(?i)(\d{1,3})\s*Ye?a?r?s?", text)
    if age_match:
        details.age = age_match.group(1).strip()

    # Gender patterns
    gender_match = re.search(r"(?i)(?:Gender|Sex)\s*[:\-\.]+\s*([Mma-z]+)", text)
    if gender_match:
        raw_gender = gender_match.group(1).strip().lower()
        if 'f' in raw_gender or 'wom' in raw_gender or 'girl' in raw_gender:
            details.gender = "Female"
        elif 'm' in raw_gender or 'boy' in raw_gender:
            details.gender = "Male"
        else:
            details.gender = raw_gender.capitalize()

    # Date patterns: "Date:", "Report Date:", "Collected On:"
    # DD/MM/YYYY or DD-MM-YYYY or DD.MM.YYYY
    date_match = re.search(r"(?i)(?:Date|Reported|Collected)\s*[:\-\.]+\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})", text)
    if date_match:
        details.report_date = date_match.group(1).strip()

    return details
