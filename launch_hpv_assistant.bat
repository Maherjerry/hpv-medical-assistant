@echo off
echo Starting HPV Medical Assistant...

REM Set API key
set OPENAI_API_KEY="insert-api-key-here"
echo API Key configured

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Navigate to application directory
echo Starting HPV Medical Assistant...
cd document-chat-rag

REM Launch the application
echo HPV Medical Assistant will open at: http://localhost:8501
streamlit run hpv_medical_assistant.py

pause
