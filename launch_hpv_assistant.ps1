# HPV Medical Assistant Launcher
# Professional medical information system

Write-Host "Starting HPV Medical Assistant..." -ForegroundColor Green

# Set API key
$env:OPENAI_API_KEY="insert-api-key-here"
Write-Host "API Key configured" -ForegroundColor Green

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Navigate to application directory
Write-Host "Starting HPV Medical Assistant..." -ForegroundColor Yellow
cd document-chat-rag

# Launch the application
Write-Host "HPV Medical Assistant will open at: http://localhost:8501" -ForegroundColor Cyan
streamlit run hpv_medical_assistant.py
