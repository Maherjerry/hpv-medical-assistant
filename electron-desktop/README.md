# HPV Medical Assistant - Desktop App

Build native Windows/Mac/Linux desktop applications using Electron.

## Prerequisites

- **Node.js** (v16+) - [Download](https://nodejs.org/)
- **Python 3.8+** with Streamlit installed
- **OpenAI API Key** set in environment variables

## Quick Setup

### 1. Install Dependencies

```bash
cd electron-desktop
npm install
```

### 2. Set API Key

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

**Mac/Linux:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

### 3. Run Desktop App

```bash
npm start
```

The app will launch in a native window!

## Build Executables

### Windows
```bash
npm run build-win
```
Output: `dist/HPV Medical Assistant Setup.exe`

### macOS
```bash
npm run build-mac
```
Output: `dist/HPV Medical Assistant.dmg`

### Linux
```bash
npm run build-linux
```
Output: `dist/HPV Medical Assistant.AppImage`

## What It Does

- Wraps the Streamlit app in a native desktop window
- Auto-starts the Streamlit server (port 8501)
- Provides desktop menus (File, Edit, View, Help)
- Includes "About" dialog with MRC branding
- Handles server shutdown automatically

## Troubleshooting

**"Python not found" error?**
- Ensure Python is in your system PATH
- Test: `python --version`

**"Streamlit not found" error?**
- Install Streamlit: `pip install streamlit`
- Test: `streamlit --version`

**Port 8501 already in use?**
- Close other Streamlit instances
- Or change port in `main.js` (line 11)

**App window blank?**
- Check that `document-chat-rag/hpv_medical_assistant.py` exists
- Check terminal for error messages

## Packaging Notes

- Executables include Node.js runtime (~120-150MB)
- First launch may take longer (Streamlit startup)
- Documents are included from `document-chat-rag/documents/`
- API key must be set before running

---

**Desktop App Version:** 2.0.0  
**MRC Unit The Gambia at LSHTM**
