"""
HPV Medical Assistant - Main Application
Professional medical information system for HPV-related queries
"""

import streamlit as st
from datetime import datetime
import sys
import os

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils import load_documents_from_folder, chat_with_documents


def load_custom_css():
    """Load custom CSS styles"""
    try:
        with open('static/styles.css', 'r') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("CSS file not found. Using default styles.")


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "available_documents" not in st.session_state:
        st.session_state.available_documents = {}
    if "selected_document" not in st.session_state:
        st.session_state.selected_document = None
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []
    if "documents_loaded" not in st.session_state:
        st.session_state.documents_loaded = False


def load_documents_automatically():
    """Automatically load documents in the background"""
    if not st.session_state.documents_loaded:
        with st.spinner("Initializing medical knowledge base..."):
            st.session_state.available_documents = load_documents_from_folder()
            st.session_state.documents_loaded = True
        return len(st.session_state.available_documents)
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


def render_header():
    """Render the main header with MRC logo"""
    # Logo is rendered in render_chat_interface, so skip here
    pass


def render_sidebar():
    """Render the sidebar with MRC logo and conversation history"""
    with st.sidebar:
        # Add MRC logo at top of sidebar
        try:
            st.image("images/mrc.png", use_container_width=True)
            st.markdown("<br>", unsafe_allow_html=True)  # Add spacing
        except:
            pass  # If logo not found, continue without it
        # Conversation History Section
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
        
        # Clear buttons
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


def render_quick_questions():
    """Render quick question buttons"""
    if st.session_state.available_documents:
        st.markdown('<h4>Quick Questions</h4>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("What is HPV?", type="secondary", use_container_width=True):
                process_quick_question("What is HPV?")
        
        with col2:
            if st.button("HPV Symptoms", type="secondary", use_container_width=True):
                process_quick_question("What are the symptoms of HPV?")
        
        with col3:
            if st.button("HPV Prevention", type="secondary", use_container_width=True):
                process_quick_question("How can HPV be prevented?")
        
        col4, col5, col6 = st.columns(3)
        
        with col4:
            if st.button("HPV Vaccine", type="secondary", use_container_width=True):
                process_quick_question("Tell me about the HPV vaccine")
        
        with col5:
            if st.button("HPV Treatment", type="secondary", use_container_width=True):
                process_quick_question("What treatments are available for HPV?")
        
        with col6:
            if st.button("Cervical Cancer", type="secondary", use_container_width=True):
                process_quick_question("How does HPV relate to cervical cancer?")


def process_quick_question(question: str):
    """Process a quick question and generate response"""
    if not st.session_state.available_documents:
        st.error("Medical knowledge base is still loading. Please wait a moment and try again.")
        return
    
    st.session_state.messages.append({"role": "user", "content": question})
    
    with st.spinner("Response loading..."):
        response = chat_with_documents(question, st.session_state.available_documents)
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    if len(st.session_state.messages) >= 2:
        save_conversation()
    st.rerun()


def render_chat_interface():
    """Render the main chat interface"""
    # Automatically load documents in background
    doc_count = load_documents_automatically()
    
    # Add MRC logo and title at top of main area
    try:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.image("images/mrc.png", use_container_width=True)
    except:
        pass
    
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    st.markdown('<h2 style="text-align: center;">HPV Medical Information Assistant</h2>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #64748b; font-size: 0.9rem;">MRC Unit The Gambia at LSHTM</p>', unsafe_allow_html=True)
    
    # Show clean status (only if documents are loaded)
    if doc_count > 0:
        st.success(f"Medical knowledge base ready with {doc_count} reference documents")
    else:
        st.warning("Medical knowledge base is initializing...")
    
    # Quick questions
    render_quick_questions()
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question about HPV or medical information..."):
        if not st.session_state.available_documents:
            st.error("Medical knowledge base is still loading. Please wait a moment and try again.")
            st.stop()
        
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Response loading..."):
                response = chat_with_documents(prompt, st.session_state.available_documents)
                st.markdown(response)
        
        # Add assistant response
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Auto-save conversation
        if len(st.session_state.messages) >= 2:
            save_conversation()
    
    # Instructions (only show if no documents loaded)
    if not st.session_state.available_documents:
        st.info("""
        **Medical Knowledge Base Initializing...**
        
        The system is loading medical reference documents. Once ready, you can ask questions such as:
        
        - "What is HPV?"
        - "What are the symptoms of HPV?"
        - "How can HPV be prevented?"
        - "Tell me about the HPV vaccine"
        - "What treatments are available for HPV?"
        """)
    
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


def main():
    """Main application function"""
    # Configure page
    st.set_page_config(
        page_title="HPV Medical Assistant - MRC Gambia",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS to remove white space and hide Streamlit branding
    st.markdown("""
        <style>
        /* Reduce top padding and margins */
        .main .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            max-width: 100%;
        }
        
        /* Reduce sidebar padding */
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1rem;
        }
        
        /* Remove extra margins */
        .main > div {
            padding-top: 0rem;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Center logo nicely */
        img {
            display: block;
            margin-left: auto;
            margin-right: auto;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Load custom CSS
    load_custom_css()
    
    # Initialize session state
    initialize_session_state()
    
    # Render components
    render_header()
    render_sidebar()
    render_chat_interface()
    render_footer()


if __name__ == "__main__":
    main()
