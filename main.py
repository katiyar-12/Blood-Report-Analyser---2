from Extraction_Pipeline.assemble import extract_pydantic_output     
from Report_Generation_Pipeline.stage1_report import make_pdf


pyd = extract_pydantic_output("blood report.pdf")
make_pdf(pyd)

print("YEP")