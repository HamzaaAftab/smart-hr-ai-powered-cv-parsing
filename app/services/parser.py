import os
import tempfile
from fastapi import UploadFile
from llama_parse import LlamaParse
from dotenv import load_dotenv

load_dotenv()

# Initialize parser globally to reuse it
llama_parser = LlamaParse(
    api_key=os.getenv("LLAMA_PARSE_API_KEY"),
    result_type="markdown", # Markdown is great for layout-aware parsing (tables, lists)
    verbose=True
)

async def parse_cv(file: UploadFile) -> str:
    """
    Takes an uploaded file (CV), saves it temporarily, and sends it to LlamaParse.
    Returns the extracted text as a string.
    """
    if not os.getenv("LLAMA_PARSE_API_KEY"):
        raise ValueError("LLAMA_PARSE_API_KEY is missing in environment variables.")

    temp_file_path = ""
    try:
        # Step A: Get the file extension (e.g., .pdf, .docx)
        suffix = os.path.splitext(file.filename)[1] 
        
        # Step B: Create a temporary file because LlamaParse needs a physical file path
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            # Read the uploaded file's binary data and write to our temporary file
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Step C: Parse the document using LlamaParse
        # We use aload_data (async) so the server isn't blocked while waiting for LlamaParse
        documents = await llama_parser.aload_data(file_path=temp_file_path)
        
        # Step D: Combine text from all pages/documents returned
        extracted_text = "\n\n".join([doc.text for doc in documents])
        return extracted_text

    except Exception as e:
        print(f"Error parsing CV: {e}")
        raise e

    finally:
        # Step E: Cleanup! Always delete the temporary file so we don't fill up the server hard drive
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)


