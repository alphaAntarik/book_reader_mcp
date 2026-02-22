import shutil
import os
from fastapi import FastAPI, UploadFile, File
from client.multi_llm import MultiModelClient

app = FastAPI(title="MCP Book Arena")

# Initialize the Client once
client = MultiModelClient()

@app.post("/analyze_book")
async def analyze_book_endpoint(file: UploadFile = File(...)):
    # 1. Save the uploaded file temporarily so the tool can read it
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        print(f"--- New Job: {file.filename} ---")
        
        # 2. Delegate to the Client
        summary_results = client.summarize_everywhere(temp_filename)
        
        return {
            "book_name": file.filename,
            "analysis": summary_results
        }
        
    finally:
        # 3. Cleanup: Delete the temp file
        if os.path.exists(temp_filename):
            os.remove(temp_filename)