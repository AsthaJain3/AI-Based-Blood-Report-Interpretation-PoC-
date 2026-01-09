from fpdf import FPDF
import textwrap

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Blood Analysis Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, label):
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 6, label, 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, text):
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 5, text)
        self.ln()

def generate_pdf_report(analysis_data, output_path):
    pdf = PDFReport()
    pdf.add_page()
    
    # 1. Patient Details
    pdf.chapter_title("Patient Information")
    pd = analysis_data.get("patient_details", {})
    p_text = f"Name: {pd.get('name', 'Unknown')}\n"
    p_text += f"Age: {pd.get('age', 'Unknown')}   Gender: {pd.get('gender', 'Unknown')}\n"
    p_text += f"Date: {pd.get('date', 'Unknown')}"
    pdf.chapter_body(p_text)
    
    # 2. Summary
    pdf.chapter_title("Executive Summary")
    pdf.chapter_body(analysis_data.get("summary", "No summary available."))
    
    # 3. Health Score
    score = analysis_data.get("health_score", 0)
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 10, f"Overall Health Score: {score}/100", 0, 1)
    pdf.ln(2)

    # 4. Biomarkers Table
    pdf.chapter_title("Detailed Biomarker Analysis")
    
    # Simple Table Header
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(60, 7, "Test Name", 1)
    pdf.cell(30, 7, "Value", 1)
    pdf.cell(30, 7, "Unit", 1)
    pdf.cell(30, 7, "Status", 1)
    pdf.ln()
    
    pdf.set_font('Arial', '', 10)
    biomarkers = analysis_data.get("biomarkers", [])
    
    for b in biomarkers:
        name = b.get('name', '')[:25] # Truncate 
        val = str(b.get('value', ''))
        unit = b.get('unit', '')
        status = b.get('status', '')
        
        # Color coding for status? FPDF is tricky with row-based color, keeping simple for now.
        pdf.cell(60, 7, name, 1)
        pdf.cell(30, 7, val, 1)
        pdf.cell(30, 7, unit, 1)
        pdf.cell(30, 7, status, 1)
        pdf.ln()
    
    pdf.ln(10)
    
    # 5. Recommendations
    pdf.chapter_title("Recommendations")
    recs = analysis_data.get("recommendations", {})
    
    if recs.get("diet"):
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 6, "Dietary Advice:", 0, 1)
        pdf.set_font('Arial', '', 10)
        for r in recs["diet"]:
            pdf.multi_cell(0, 5, f"- {r}")
        pdf.ln(2)
            
    if recs.get("lifestyle"):
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 6, "Lifestyle Changes:", 0, 1)
        pdf.set_font('Arial', '', 10)
        for r in recs["lifestyle"]:
            pdf.multi_cell(0, 5, f"- {r}")
            
    pdf.output(output_path)
    return output_path
