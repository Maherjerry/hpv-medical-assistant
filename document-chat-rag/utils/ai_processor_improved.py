"""
Advanced AI Processing Utilities for HPV Medical Assistant
Implements semantic search using OpenAI embeddings for intelligent content selection
"""

import os
import numpy as np
import streamlit as st
from openai import OpenAI
from typing import Dict, Any, List, Tuple
import hashlib


def chunk_document(content: str, chunk_size: int = 800, overlap: int = 200) -> List[Dict[str, Any]]:
    """
    Split document into overlapping chunks for better context preservation
    
    Args:
        content: Document text
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks in characters
        
    Returns:
        List of chunks with metadata
    """
    chunks = []
    start = 0
    chunk_id = 0
    
    while start < len(content):
        end = min(start + chunk_size, len(content))
        chunk_text = content[start:end]
        
        # Create chunk with metadata
        chunks.append({
            "id": chunk_id,
            "text": chunk_text,
            "start_pos": start,
            "end_pos": end,
            "length": len(chunk_text)
        })
        
        chunk_id += 1
        start += chunk_size - overlap  # Move forward with overlap
    
    return chunks


@st.cache_data(ttl=3600, show_spinner=False)  # Cache embeddings silently
def get_embeddings(texts: List[str], _api_key: str, batch_size: int = 100) -> List[List[float]]:
    """
    Get embeddings for a list of texts using OpenAI API with batching
    Cached to avoid redundant API calls. Processes in batches to handle large document sets.
    
    Args:
        texts: List of text strings
        _api_key: OpenAI API key (underscore prevents hashing)
        batch_size: Number of texts to process per API call (default 100)
        
    Returns:
        List of embedding vectors
    """
    try:
        client = OpenAI(api_key=_api_key)
        all_embeddings = []
        
        # Process in batches to handle large document collections
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            response = client.embeddings.create(
                model="text-embedding-3-small",  # Cost-effective model
                input=batch
            )
            
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)
        
        return all_embeddings
    
    except Exception as e:
        st.error(f"Error getting embeddings: {e}")
        return []


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculate cosine similarity between two vectors
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Similarity score between -1 and 1
    """
    vec1_np = np.array(vec1)
    vec2_np = np.array(vec2)
    
    dot_product = np.dot(vec1_np, vec2_np)
    norm1 = np.linalg.norm(vec1_np)
    norm2 = np.linalg.norm(vec2_np)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return float(dot_product / (norm1 * norm2))


def semantic_content_selection(
    question: str, 
    documents: Dict[str, Any], 
    api_key: str,
    top_k_chunks: int = 5,
    chunk_size: int = 800
) -> Tuple[str, List[Dict]]:
    """
    Use semantic search with embeddings to find most relevant document sections
    
    Args:
        question: User question
        documents: Dictionary of loaded documents
        api_key: OpenAI API key
        top_k_chunks: Number of top chunks to return
        chunk_size: Size of each chunk in characters
        
    Returns:
        Tuple of (concatenated_content, ranked_chunks)
    """
    try:
        # Step 1: Chunk all documents
        all_chunks = []
        for doc_name, doc_data in documents.items():
            content = doc_data["content"]
            chunks = chunk_document(content, chunk_size=chunk_size)
            
            # Add document name to each chunk
            for chunk in chunks:
                chunk["document"] = doc_name
                all_chunks.append(chunk)
        
        if not all_chunks:
            return "", []
        
        # Step 2: Get embeddings for question
        question_embedding = get_embeddings([question], api_key)[0]
        
        if not question_embedding:
            # Fallback to first chunks if embeddings fail
            top_chunks = all_chunks[:top_k_chunks]
            content = "\n\n".join([
                f"=== {chunk['document']} ===\n{chunk['text']}" 
                for chunk in top_chunks
            ])
            return content, top_chunks
        
        # Step 3: Get embeddings for all chunks (cached)
        chunk_texts = [chunk["text"] for chunk in all_chunks]
        chunk_embeddings = get_embeddings(chunk_texts, api_key)
        
        if not chunk_embeddings:
            # Fallback if embeddings fail
            top_chunks = all_chunks[:top_k_chunks]
            content = "\n\n".join([
                f"=== {chunk['document']} ===\n{chunk['text']}" 
                for chunk in top_chunks
            ])
            return content, top_chunks
        
        # Step 4: Calculate similarity scores
        similarities = []
        for idx, chunk_embedding in enumerate(chunk_embeddings):
            similarity = cosine_similarity(question_embedding, chunk_embedding)
            all_chunks[idx]["similarity"] = similarity
            similarities.append((idx, similarity))
        
        # Step 5: Sort by similarity and get top K chunks
        similarities.sort(key=lambda x: x[1], reverse=True)
        top_chunk_indices = [idx for idx, _ in similarities[:top_k_chunks]]
        
        # Step 6: Get top chunks and sort by position (maintain document flow)
        top_chunks = [all_chunks[idx] for idx in top_chunk_indices]
        top_chunks.sort(key=lambda x: (x["document"], x["start_pos"]))
        
        # Step 7: Concatenate content
        content_parts = []
        current_doc = None
        
        for chunk in top_chunks:
            if chunk["document"] != current_doc:
                content_parts.append(f"\n\n=== DOCUMENT: {chunk['document']} ===\n")
                current_doc = chunk["document"]
            content_parts.append(chunk["text"])
        
        return "".join(content_parts), top_chunks
    
    except Exception as e:
        st.error(f"Error in semantic search: {e}")
        # Fallback to simple approach
        fallback_content = ""
        for doc_name, doc_data in documents.items():
            fallback_content += f"\n\n=== DOCUMENT: {doc_name} ===\n"
            fallback_content += doc_data["content"][:3000]
        return fallback_content, []


def chat_with_documents(question: str, documents: Dict[str, Any]) -> str:
    """
    Send question to OpenAI API with semantically selected document content
    Uses embeddings-based semantic search for optimal content selection
    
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
        
        # Use semantic search to find most relevant content (background processing)
        relevant_content, top_chunks = semantic_content_selection(
            question=question,
            documents=documents,
            api_key=api_key,
            top_k_chunks=5,  # Get top 5 most relevant chunks
            chunk_size=800   # 800 character chunks with overlap
        )
        
        # Show relevance scores in sidebar (optional - for debugging)
        if top_chunks and st.sidebar:
            with st.sidebar.expander("Semantic Search Details", expanded=False):
                st.write("**Top Relevant Sections:**")
                for i, chunk in enumerate(top_chunks[:3], 1):
                    score = chunk.get("similarity", 0)
                    st.write(f"{i}. {chunk['document']} (Relevance: {score:.2%})")
        
        # Get list of actual document names for accurate citation
        available_docs = list(documents.keys())
        doc_list = ", ".join(available_docs)
        
        # Create optimized prompt with intelligent citation chain handling
        prompt = f"""
        You are an HPV information assistant. Answer the user's question concisely based on the document sections below.
        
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
        
        RELEVANT DOCUMENT SECTIONS:
        {relevant_content}
        
        QUESTION: {question}
        
        Instructions:
        - Give a clear, concise answer (2-4 sentences for simple questions)
        - Only use information from the provided sections above
        - Always cite the PDF name first, then original sources if mentioned
        - If the sections don't contain the answer, say "The documents don't contain specific information about this topic"
        - Keep responses focused and to the point
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a concise HPV information assistant. Answer based on provided document content. Cite using this format: Document_Name.pdf (Original_Source) when sources are mentioned in the text. Available documents: {doc_list}."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,  # Concise responses
            temperature=0.1  # Focused responses
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        st.error(f"Error calling API: {e}")
        return f"Sorry, I encountered an error: {str(e)}"

