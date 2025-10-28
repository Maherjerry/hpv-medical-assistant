"""
HPV Medical Assistant - Cloud Deployment Version
Optimized for Streamlit Cloud with mobile responsiveness and semantic search
Developed at MRC Unit The Gambia at LSHTM
"""

import streamlit as st
import os
import glob
from datetime import datetime
from openai import OpenAI
import PyPDF2
import numpy as np
from typing import List, Dict, Any, Tuple


# ============================================================================
# DOCUMENT PROCESSING
# ============================================================================

def load_documents_from_folder(folder_path="documents"):
    """Load all PDF documents from a folder (silent background loading)"""
    documents = {}
    
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        return documents
    
    pdf_files = glob.glob(os.path.join(folder_path, "*.pdf"))
    
    for pdf_file in pdf_files:
        try:
            with open(pdf_file, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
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
                    
        except Exception as e:
            pass  # Silent error handling
    
    return documents


def chunk_document(text: str, chunk_size: int = 800, overlap: int = 200) -> List[str]:
    """Split document into overlapping chunks for better context preservation"""
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        
        if chunk.strip():
            chunks.append(chunk)
        
        start += (chunk_size - overlap)
    
    return chunks


@st.cache_data(ttl=3600, show_spinner=False)
def get_embeddings(texts: List[str], _api_key: str, batch_size: int = 100) -> List[List[float]]:
    """
    Get embeddings for texts using OpenAI API with batching (cached silently)
    """
    try:
        client = OpenAI(api_key=_api_key)
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input=batch
            )
            
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)
        
        return all_embeddings
    
    except Exception as e:
        st.error(f"Error getting embeddings: {e}")
        return []


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two vectors"""
    vec1_array = np.array(vec1)
    vec2_array = np.array(vec2)
    
    dot_product = np.dot(vec1_array, vec2_array)
    norm1 = np.linalg.norm(vec1_array)
    norm2 = np.linalg.norm(vec2_array)
    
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
    Select most relevant content using semantic search with embeddings
    """
    all_chunks = []
    chunk_metadata = []
    
    # Chunk all documents
    for doc_name, doc_data in documents.items():
        chunks = chunk_document(doc_data["content"], chunk_size=chunk_size)
        
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            chunk_metadata.append({
                "document": doc_name,
                "chunk_index": i,
                "chunk_text": chunk[:200]
            })
    
    if not all_chunks:
        return "", []
    
    # Get embeddings
    question_embedding = get_embeddings([question], api_key)[0]
    chunk_embeddings = get_embeddings(all_chunks, api_key)
    
    if not chunk_embeddings:
        return "", []
    
    # Calculate similarities
    similarities = []
    for i, chunk_emb in enumerate(chunk_embeddings):
        sim = cosine_similarity(question_embedding, chunk_emb)
        similarities.append((i, sim, all_chunks[i], chunk_metadata[i]))
    
    # Sort by similarity
    similarities.sort(key=lambda x: x[1], reverse=True)
    
    # Get top-k chunks
    top_chunks = similarities[:top_k_chunks]
    
    # Build content string
    relevant_content = ""
    top_chunk_info = []
    
    for idx, (chunk_idx, similarity, chunk_text, metadata) in enumerate(top_chunks, 1):
        relevant_content += f"\n\n=== DOCUMENT: {metadata['document']} (Relevance: {similarity*100:.2f}%) ===\n"
        relevant_content += chunk_text
        
        top_chunk_info.append({
            "document": metadata["document"],
            "relevance": f"{similarity*100:.2f}%",
            "preview": metadata["chunk_text"]
        })
    
    return relevant_content, top_chunk_info


# ============================================================================
# AI PROCESSING
# ============================================================================

def chat_with_documents(question: str, documents: Dict[str, Any]) -> str:
    """Send question to OpenAI API with semantically selected content"""
    try:
        api_key = st.secrets.get("openai", {}).get("api_key") or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            st.error("OpenAI API key not found. Please configure it in Streamlit secrets.")
            return "Error: API key not configured"
        
        client = OpenAI(api_key=api_key)
        
        # Use semantic search (background processing)
        relevant_content, top_chunks = semantic_content_selection(
            question=question,
            documents=documents,
            api_key=api_key,
            top_k_chunks=5,
            chunk_size=800
        )
        
        # Store top chunks in session state for display
        st.session_state.last_search_results = top_chunks
        
        doc_list = ", ".join(documents.keys())
        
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
                {"role": "system", "content": f"You are a concise HPV information assistant providing evidence-based answers with proper citations. Use dual citation format: PDF name + original source when mentioned. Available documents: {doc_list}."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.1
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        st.error(f"Error calling API: {e}")
        return f"Sorry, I encountered an error: {str(e)}"


# ============================================================================
# UI STYLING
# ============================================================================

def load_custom_css():
    """Load custom CSS styles optimized for mobile"""
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    /* Reduce white space */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Mobile-first responsive design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 1.8rem !important;
        }
        .main-header p {
            font-size: 0.9rem !important;
        }
        .chat-container {
            padding: 1rem !important;
        }
    }
    
    /* Chat Container */
    .chat-container {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #e5e7eb;
    }
    
    /* Sidebar Sections */
    .sidebar-section {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .sidebar-section h3 {
        color: #1f2937;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #3b82f6;
        padding-bottom: 0.5rem;
    }
    
    /* Mobile-optimized buttons */
    .stButton > button {
        background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-weight: 500;
        transition: all 0.2s ease;
        width: 100%;
        margin-bottom: 0.5rem;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #2563eb 0%, #1d4ed8 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    }
    
    /* Responsive columns for mobile */
    @media (max-width: 768px) {
        .stColumns {
            flex-direction: column;
        }
        .stColumn {
            width: 100% !important;
        }
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ============================================================================
# SESSION STATE
# ============================================================================

def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "available_documents" not in st.session_state:
        st.session_state.available_documents = {}
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []
    if "documents_loaded" not in st.session_state:
        st.session_state.documents_loaded = False
    if "last_search_results" not in st.session_state:
        st.session_state.last_search_results = []


def load_documents_automatically():
    """Automatically load documents in the background"""
    if not st.session_state.documents_loaded:
        st.session_state.available_documents = load_documents_from_folder()
        st.session_state.documents_loaded = True
    return len(st.session_state.available_documents)


def save_conversation():
    """Save current conversation to history"""
    if st.session_state.messages:
        conversation = {
            "id": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "timestamp": datetime.now().isoformat(),
            "messages": st.session_state.messages.copy(),
            "documents_used": list(st.session_state.available_documents.keys())
        }
        st.session_state.conversation_history.append(conversation)
        return conversation["id"]
    return None


# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_header():
    """Render the main header with MRC branding"""
    st.markdown('<h2 style="text-align: center;">HPV Medical Information Assistant</h2>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #64748b; font-size: 0.9rem;">MRC Unit The Gambia at LSHTM</p>', unsafe_allow_html=True)


def render_sidebar():
    """Render the sidebar with conversation history"""
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown('<h3>Conversation History</h3>', unsafe_allow_html=True)
        
        if st.session_state.conversation_history:
            for conv in reversed(st.session_state.conversation_history):
                timestamp = datetime.fromisoformat(conv["timestamp"]).strftime("%Y-%m-%d %H:%M")
                if st.button(f"{timestamp} ({len(conv['messages'])} messages)", key=conv["id"]):
                    st.session_state.messages = conv["messages"].copy()
                    st.rerun()
        else:
            st.info("No conversation history yet. Start asking questions!")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Clear Chat"):
                st.session_state.messages = []
                st.rerun()
        
        with col2:
            if st.button("Clear History"):
                st.session_state.conversation_history = []
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Show semantic search results if available
        if st.session_state.last_search_results:
            with st.expander("Semantic Search Details"):
                st.markdown("**Top Relevant Sections:**")
                for i, result in enumerate(st.session_state.last_search_results, 1):
                    st.markdown(f"**{i}. {result['document']}** (Relevance: {result['relevance']})")
                    st.caption(f"Preview: {result['preview']}...")


def render_quick_questions():
    """Render quick question buttons optimized for mobile"""
    if st.session_state.available_documents:
        st.markdown('<h4>Quick Questions</h4>', unsafe_allow_html=True)
        
        questions = [
            ("What is HPV?", "What is HPV?"),
            ("HPV Symptoms", "What are the symptoms of HPV?"),
            ("HPV Prevention", "How can HPV be prevented?"),
            ("HPV Vaccine", "Tell me about the HPV vaccine"),
            ("HPV Treatment", "What treatments are available for HPV?"),
            ("Cervical Cancer", "How does HPV relate to cervical cancer?")
        ]
        
        cols = st.columns(2)
        for i, (button_text, question) in enumerate(questions):
            with cols[i % 2]:
                if st.button(button_text, type="secondary", use_container_width=True):
                    process_quick_question(question)


def process_quick_question(question: str):
    """Process a quick question and generate response"""
    if not st.session_state.available_documents:
        st.error("Medical knowledge base is still loading. Please wait a moment and try again.")
        return
    
    st.session_state.messages.append({"role": "user", "content": question})
    
    with st.spinner("Response loading..."):
        try:
            response = chat_with_documents(question, st.session_state.available_documents)
            st.session_state.messages.append({"role": "assistant", "content": response})
        except Exception as e:
            error_msg = f"Error processing question: {str(e)}"
            st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    if len(st.session_state.messages) >= 2:
        save_conversation()
    st.rerun()


def render_chat_interface():
    """Render the main chat interface"""
    doc_count = load_documents_automatically()
    
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    if doc_count > 0:
        st.success(f"Medical knowledge base ready with {doc_count} reference documents")
    else:
        st.warning("Medical knowledge base is initializing...")
    
    render_quick_questions()
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    if prompt := st.chat_input("Ask a question about HPV or medical information..."):
        if not st.session_state.available_documents:
            st.error("Medical knowledge base is still loading. Please wait a moment and try again.")
            st.stop()
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Response loading..."):
                try:
                    response = chat_with_documents(prompt, st.session_state.available_documents)
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    error_msg = f"Error processing your question: {str(e)}"
                    st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
        
        if len(st.session_state.messages) >= 2:
            save_conversation()
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_footer():
    """Render the footer"""
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #64748b; font-size: 0.875rem; padding: 1rem 0;">
        <strong>HPV Medical Assistant</strong> • Powered by OpenAI GPT-3.5-turbo • Professional Medical Information System
        <br><br>
        <em>This system provides information for educational purposes only. Always consult healthcare professionals for medical advice.</em>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application function"""
    st.set_page_config(
        page_title="HPV Medical Assistant - MRC Gambia",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    load_custom_css()
    initialize_session_state()
    
    render_header()
    render_sidebar()
    render_chat_interface()
    render_footer()


if __name__ == "__main__":
    main()
