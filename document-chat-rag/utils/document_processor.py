"""
Document Processing Utilities for HPV Medical Assistant
Handles PDF loading, text extraction, and content management
"""

import os
import glob
import streamlit as st
import PyPDF2
from typing import Dict, Any


def load_documents_from_folder(folder_path: str = "documents") -> Dict[str, Any]:
    """
    Load all PDF documents from a folder
    
    Args:
        folder_path: Path to the documents folder
        
    Returns:
        Dictionary containing document data
    """
    documents = {}
    
    # Create documents folder if it doesn't exist
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        # Don't show folder creation message to users
        return documents
    
    # Find all PDF files
    pdf_files = glob.glob(os.path.join(folder_path, "*.pdf"))
    
    for pdf_file in pdf_files:
        try:
            with open(pdf_file, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():  # Only add non-empty pages
                        text += f"\n--- Page {page_num + 1} ---\n"
                        text += page_text + "\n"
                
                text = text.replace('\n\n\n', '\n\n').strip()
                
                if text:
                    filename = os.path.basename(pdf_file)
                    documents[filename] = {
                        "content": text,
                        "length": len(text),
                        "pages": len(pdf_reader.pages),
                        "path": pdf_file
                    }
                    # Don't show loading messages to users - silent loading
                else:
                    # Silent error handling - don't show to users
                    pass
                    
        except Exception as e:
            # Silent error handling - don't show to users
            pass
    
    return documents


def find_relevant_sections(content: str, question: str, max_chars: int) -> str:
    """
    Find content sections most relevant to the question
    
    Args:
        content: Document content to search
        question: User question
        max_chars: Maximum characters to return
        
    Returns:
        Relevant content section
    """
    question_words = question.split()
    content_lower = content.lower()
    
    # Find positions of question keywords
    keyword_positions = []
    for word in question_words:
        if len(word) > 3:  # Skip short words
            pos = content_lower.find(word)
            if pos != -1:
                keyword_positions.append(pos)
    
    if not keyword_positions:
        return content[:max_chars]  # Fallback to beginning
    
    # Take content around keyword positions
    start_pos = max(0, min(keyword_positions) - 500)
    end_pos = min(len(content), start_pos + max_chars)
    
    return content[start_pos:end_pos]
