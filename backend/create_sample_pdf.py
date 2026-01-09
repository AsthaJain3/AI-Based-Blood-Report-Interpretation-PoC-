from fpdf import FPDF

def create_sample_report():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    lines = [
        "Patient Name: John Doe",
        "Age: 45   Gender: Male",
        "Date: 2023-10-27",
        "",
        "COMPLETE BLOOD COUNT (CBC)",
        "------------------------------------------------",
        "Test Name              Result      Unit      Ref. Range",
        "------------------------------------------------",
        "Hemoglobin             11.5        g/dL      13.0-17.0", # Low
        "WBC                    12500       /cumm     4000-11000", # High
        "RBC                    4.8         million   4.5-5.5",
        "Platelets              250000      lakh/cumm 1.5-4.5",
        "",
        "BIOCHEMISTRY",
        "------------------------------------------------",
        "Fasting Glucose        110         mg/dL     70-100", # High
        "HbA1c                  6.2         %         < 5.7",  # High
        "Total Cholesterol      210         mg/dL     < 200",  # High
        "LDL                    130         mg/dL     < 100",  # High
        "HDL                    35          mg/dL     > 40",   # Low
        "Triglycerides          160         mg/dL     < 150",  # High
        "Vitamin D              25          ng/mL     30-100", # Low
        "Vitamin B12            300         pg/mL     200-900",
        "TSH                    2.5         uIU/mL    0.4-4.0"
    ]
    
    for line in lines:
        pdf.cell(200, 10, txt=line, ln=1, align='L')
        
    pdf.output("sample_report.pdf")
    print("Created sample_report.pdf")

if __name__ == "__main__":
    create_sample_report()
