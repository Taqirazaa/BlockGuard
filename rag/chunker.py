from typing import List, Dict, Any

def chunk_documents(documents: List[Dict[str, Any]], chunk_size: int = 2400, chunk_overlap: int = 320) -> List[Dict[str, Any]]:
    """
    Splits documents into smaller chunks using a character-based sliding window.
    
    Args:
        documents: List of document dictionaries with 'content' and 'metadata'.
        chunk_size: Target size of each chunk in characters.
                    Default 2400 chars is approx 600 tokens (4 chars/token).
        chunk_overlap: Number of overlapping characters between chunks.
                       Default 320 chars is approx 80 tokens.
        
    Returns:
        List of chunked document dictionaries.
    """
    chunked_docs = []
    
    for doc in documents:
        text = doc.get('content', '')
        metadata = doc.get('metadata', {})
        
        # Skip empty documents
        if not text:
            continue
            
        # If the text is shorter than the chunk size, keep it as one chunk
        if len(text) <= chunk_size:
            chunked_docs.append({
                'content': text,
                'metadata': metadata.copy()
            })
            continue
            
        # Sliding window chunking
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end]
            
            # Update metadata to include chunk index or offset if needed for traceability
            chunk_metadata = metadata.copy()
            chunk_metadata['chunk_start_char'] = start
            chunk_metadata['chunk_end_char'] = end
            
            chunked_docs.append({
                'content': chunk_text,
                'metadata': chunk_metadata
            })
            
            # Stop if we've reached the end of the text
            if end == len(text):
                break
                
            # Move the window forward, ensuring we don't get stuck if overlap >= chunk_size
            step = max(1, chunk_size - chunk_overlap)
            start += step
            
    return chunked_docs