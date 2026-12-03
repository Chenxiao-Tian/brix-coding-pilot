"""Optional: rebuild the PDF from report.html with WeasyPrint 68.0.

The verified PDF uses Noto Sans CJK SC and DejaVu fonts installed on the host.
Missing fonts can change layout; visually inspect the resulting pages.
"""
from pathlib import Path
from weasyprint import HTML

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent.parent / 'Brix_FrontierCode_Pilot_CN.pdf'
HTML(filename=str(HERE / 'report.html')).write_pdf(OUTPUT)
print(OUTPUT)
