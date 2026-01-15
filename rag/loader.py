import os
from typing import List, Dict, Any
import PyPDF2

def load_documents(directory_path: str) -> List[Dict[str, Any]]:
    """
    Loads documents from a specified directory.
    Supports .pdf, .txt, and .md files.
    
    Args:
        directory_path: Path to the directory containing documents.
        
    Returns:
        List of dictionaries, where each dictionary represents a document
        and contains 'content' and 'metadata'.
    """
    documents = []
    
    if not os.path.exists(directory_path):
        print(f"Warning: Directory {directory_path} does not exist.")
        return documents

    for filename in os.listdir(directory_path):
        filepath = os.path.join(directory_path, filename)
        
        if not os.path.isfile(filepath):
            continue
            
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == '.pdf':
            docs = _load_pdf(filepath)
            documents.extend(docs)
        elif ext in ['.txt', '.md']:
            doc = _load_text(filepath)
            if doc:
                documents.append(doc)
                
    return documents

def _load_pdf(filepath: str) -> List[Dict[str, Any]]:
    docs = []
    extracted_text = ""
    
    # Method 1: Try PyPDF2
    try:
        print(f"Attempting to load PDF with PyPDF2: {filepath}")
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
                    docs.append({
                        'content': text,
                        'metadata': {
                            'source': os.path.basename(filepath),
                            'page': i + 1,
                            'type': 'pdf',
                            'method': 'pypdf2'
                        }
                    })
    except Exception as e:
        print(f"PyPDF2 error: {e}")

    # Method 2: Fallback to Gemini OCR if text is insufficient
    if len(extracted_text.strip()) < 100:
        print(f"Insufficient text extracted from {filepath} ({len(extracted_text)} chars). Attempting Gemini OCR...")
        try:
            import google.generativeai as genai
            import os
            
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                print("GEMINI_API_KEY not found, skipping OCR.")
                return docs

            genai.configure(api_key=api_key)
            
            # Upload file
            print(f"Uploading {filepath} to Gemini...")
            uploaded_file = genai.upload_file(path=filepath, display_name=os.path.basename(filepath))
            
            # Generate text
            model = genai.GenerativeModel(model_name="gemini-2.0-flash")
            response = model.generate_content([uploaded_file, "Extract all text from this document verbatim. Do not summarize."])
            
            if response.text:
                print(f"Gemini OCR successful! Extracted {len(response.text)} chars.")
                # Replace docs with single OCR'd doc
                docs = [{
                    'content': response.text,
                    'metadata': {
                        'source': os.path.basename(filepath),
                        'page': 'all',
                        'type': 'pdf',
                        'method': 'gemini_ocr'
                    }
                }]
            
            # Cleanup
            # genai.delete_file(uploaded_file.name)
            
        except Exception as e:
            print(f"Gemini OCR failed: {e}")

    return docs

def _load_text(filepath: str) -> Dict[str, Any]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
            return {
                'content': text,
                'metadata': {
                    'source': os.path.basename(filepath),
                    'type': os.path.splitext(filepath)[1][1:]
                }
            }
    except Exception as e:
        print(f"Error loading text file {filepath}: {e}")
        return None
