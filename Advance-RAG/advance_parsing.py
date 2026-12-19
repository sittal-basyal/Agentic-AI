from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0,str(ROOT))

PDF_DIR = ROOT /'data' /'input' /'pdf'

def classify_line(line:str)->str:
    '''classify an extracted pdf line by its visible structure
    
    args : 
        line: text line read from a pdf page
    
    returns:
        a label such as heading , table-row , or paragraph'''
    
    words = line.split()
    if len(words)<=10 and (line.isupper() or line.endswith(":")):
        return 'heading'

    elif len(re.findall(r"\s{2,}|\|",line))>=2:
        return 'table_row'

    return "paragraph"


def parse_pdf(path:Path)->list[dict]:
    '''
    extract structed text blocks from a pdf

    args:
    path : pdf file to read

    returns:
    records containing each blocks text and location
    '''
    try:
        import pymupdf
    except ImportError as e:
        raise  RuntimeError("Install PDF support with : uv add pymupdf ") from e

    records = []

    with pymupdf.open(path) as pdf:
        for page_number , page in enumerate(pdf,1):
           blocks =  page.get_text("block", sort = True)
           for block_number , block in  enumerate(blocks,1):
               raw_text = block[4].strip()
               if raw_text:
                   raw_lines = [line for line in raw_text.splitlines() if line.strip()]

                   kind =(classify_line(raw_lines))