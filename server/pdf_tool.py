import fitz  # PyMuPDF
from langchain_core.tools import tool

@tool
def read_book_pages(file_path: str, num_pages: int = 5) -> str:
    """

    """
    try:
        doc = fitz.open(file_path)
        text = ""
        # Safety check: don't crash if book is short
        limit = min(num_pages, len(doc))
        
        for i in range(limit):
            text += f"\n--- Page {i+1} ---\n"
            text += doc[i].get_text()
            
        doc.close()
        
        if not text:
            return "Error: The PDF appears to be empty or unreadable."
            
        return text
    except Exception as e:
        return f"System Error reading PDF: {str(e)}"