from pathlib import Path

# check whether pdf is valid 
def check_pdf(path : str) -> bool : 
    pdf_path = Path(path)
    if not pdf_path.is_file():
        return False  
    try:
        reader = PdfReader(path)
    except : 
        return False 
        
    if reader.is_encrypted:
        return False
    return False if len(reader.pages) == 0 else True


from pypdf import PdfReader
# loading and reading the pdf 
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions


def read_pdf(path : str) -> str : 
    opts = PdfPipelineOptions(do_ocr=True) 
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts) }
    )
    try : 
        doc = converter.convert(path , max_file_size=15 * 1024 * 1024 ).document
        documents = doc.export_to_markdown()
        return documents
    
    except   :
        return False


def check_extracted_markdown(text )  : 
    s =  text.strip()

    if len(s) == 0  : 
        return False 


def pdf_loader(path) : 
    if check_pdf(path) == True : 
        doc = read_pdf(path) 

        if doc != False : 
            return doc 

    return "could not load properly try again"