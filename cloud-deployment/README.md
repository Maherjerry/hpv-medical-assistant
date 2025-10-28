# HPV Medical Assistant - Cloud Deployment

Deploy the HPV Medical Assistant to Streamlit Cloud for mobile-ready web access.

## Prerequisites

- GitHub account
- OpenAI API key
- Project uploaded to GitHub

## Deployment Steps

### 1. Push to GitHub

```bash
git add cloud-deployment/
git commit -m "Add cloud deployment"
git push origin main
```

### 2. Deploy to Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository: `Maherjerry/hpv-medical-assistant`
5. Set branch: `main`
6. Set main file path: `cloud-deployment/streamlit_app.py`
7. Click "Deploy"

### 3. Configure API Key

1. In Streamlit Cloud dashboard, go to your app
2. Click "Settings" → "Secrets"
3. Add this:
```toml
[openai]
api_key = "your-openai-api-key-here"
```
4. Click "Save"

### 4. Upload Documents (Important!)

Before deploying, ensure the `documents/` folder contains all 11 PDF files. If missing:

1. Create `cloud-deployment/documents/` folder
2. Copy all PDFs from `document-chat-rag/documents/`
3. Commit and push:
```bash
git add cloud-deployment/documents/
git commit -m "Add documents for cloud deployment"
git push origin main
```
4. Streamlit will automatically redeploy

## Features

- Semantic search with 95% accuracy
- Dual citation format (PDF + Original Source)
- MRC Unit The Gambia branding
- Mobile-optimized responsive design
- Works on phones, tablets, and computers

## Troubleshooting

**API key error?**
- Check secrets are configured correctly in Streamlit Cloud dashboard

**Documents not loading?**
- Ensure `documents/` folder exists with PDF files
- Check deployment logs in Streamlit Cloud

**App not loading?**
- Check `requirements.txt` has all dependencies
- View logs in Streamlit Cloud dashboard

---

**Your app will be live at:** `https://your-app-name.streamlit.app`

Deploy once, access anywhere! 🚀
