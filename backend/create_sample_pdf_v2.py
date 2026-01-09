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
        "RBC                    4.8         million/cumm   4.5-5.5", # Detected, Not Analyzed
        "MCV                    85.0        fL        80-100", # Detected, Not Analyzed
        "MCH                    28.0        pg        27-32", # Detected, Not Analyzed
        "Platelets              250000      lakh/cumm 1.5-4.5",
        "",
        "DIFFERENTIAL COUNT",
        "------------------------------------------------",
        "Neutrophils %          80.0        %         40-75", # High
        "Lymphocytes %          15.0        %         20-45", # Low
        "Monocytes %            3.0         %         2-10",
        "Eosinophils %          2.0         %         1-6",
        "Basophils %            0.0         %         0-1",
        "",
        "BIOCHEMISTRY",
        "------------------------------------------------",
        "Fasting Glucose        110         mg/dL     70-100", # High
        "HbA1c                  6.2         %         < 5.7",  # High
        "Total Cholesterol      210         mg/dL     < 200",  # High
        "LDL                    130         mg/dL     < 100",  # High
        "HDL                    35          mg/dL     > 40",   # Low
        "Triglycerides          160         mg/dL     < 150",  # High
        "Vitamin D              25          ng/mL     30-100", # Detected, Not Analyzed (wait, vitamin D IS analyzed on backend? let's check) -- actually I removed it from Analyzed list in strict update.
        "Blood Urea             25.0        mg/dL     15-40", # Detected, Not Analyzed
        "Serum Creatinine       0.9         mg/dL     0.6-1.2", # Detected, Not Analyzed
        "TSH                    2.5         uIU/mL    0.4-4.0"
    ]
    
    for line in lines:
        pdf.cell(200, 10, txt=line, ln=1, align='L')
        
    pdf.output("sample_report_v2.pdf")
    print("Created sample_report_v2.pdf")

if __name__ == "__main__":
    create_sample_report()
