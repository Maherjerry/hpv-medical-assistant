"""
AI Processing Utilities for HPV Medical Assistant
Handles OpenAI API interactions and response generation
"""

import os
import streamlit as st
from openai import OpenAI
from typing import Dict, Any
from .document_processor import find_relevant_sections


def chat_with_documents(question: str, documents: Dict[str, Any]) -> str:
    """
    Send question to OpenAI API with relevant document content
    
    Args:
        question: User question
        documents: Dictionary of loaded documents
        
    Returns:
        AI response string
    """
    try:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            st.error("OPENAI_API_KEY not found. Please set it as an environment variable.")
            return "Error: API key not configured"
        
        client = OpenAI(api_key=api_key)
        
        # Smart content selection based on question
        question_lower = question.lower()
        all_content = ""
        
        for doc_name, doc_data in documents.items():
            content = doc_data["content"]
            
            # If question is about HPV basics, use first part of documents
            if any(word in question_lower for word in ["what is", "define", "meaning", "explain"]):
                relevant_content = content[:4000]  # First 4000 chars for definitions
            # If question is about specific topics, search for relevant sections
            elif any(word in question_lower for word in ["symptom", "cause", "effect", "treatment", "prevention", "vaccine"]):
                # Find sections containing relevant keywords
                relevant_content = find_relevant_sections(content, question_lower, 3000)
            else:
                relevant_content = content[:3000]  # Default amount
            
            all_content += f"\n\n=== DOCUMENT: {doc_name} ===\n"
            all_content += relevant_content
        
        # Get list of actual document names for accurate citation
        available_docs = list(documents.keys())
        doc_list = ", ".join(available_docs)
        
        prompt = f"""
        You are an HPV information assistant. Answer the user's question concisely based on the document content below.
        
        IMPORTANT - CITATION CHAIN GUIDELINES:
        The information below comes from these documents: {doc_list}
        
        These documents may contain citations to other research papers or sources.
        
        CITATION RULES:
        1. ALWAYS cite the PDF document name as the primary source (what you actually read)
        2. If the document mentions original sources, include them in parentheses
        3. Use format: [PDF_Name] (as cited in [Original_Source]) OR [PDF_Name] ([Original_Source])
        
        EXAMPLES:
        
        If document says: "HPV is common (CDC, 2023)"
        → Cite as: "According to HPV_Knowledge_Base.pdf (CDC, 2023), HPV is common..."
        
        If document says: "Smith et al., 2020 found that HPV prevalence is 45%"
        → Cite as: "According to paperX.pdf, citing Smith et al., 2020, HPV prevalence is 45%..."
        
        If document contains general info with no specific citation:
        → Cite as: "According to WHO-EURO-HPV.pdf, HPV is..."
        
        WHY THIS MATTERS:
        - Shows what PDF the user should reference
        - Maintains academic integrity (no false primary citations)
        - Preserves original source credibility
        - Enables verification
        
        DOCUMENTS:
        {all_content}
        
        QUESTION: {question}
        
        Instructions:
        - Give a clear, concise answer (2-4 sentences for simple questions)
        - Only use information from the documents above
        - Always cite the PDF name first, then original sources if mentioned
        - If you find the information, provide it with the source document name
        - If no information is found, say "The documents don't contain specific information about this topic"
        - Keep responses focused and to the point
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a concise HPV information assistant. Answer based on provided document content. Cite using format: Document_Name.pdf (Original_Source) when sources are mentioned. Available documents: {doc_list}."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,  # Much shorter responses
            temperature=0.1  # More focused responses
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        st.error(f"Error calling API: {e}")
        return f"Sorry, I encountered an error: {str(e)}"
