# HPV Medical Assistant

An intelligent medical chatbot developed at **MRC Unit The Gambia at LSHTM** to provide reliable, evidence-based information about Human Papillomavirus (HPV). The system helps healthcare workers, students, and the general public get accurate answers to HPV-related questions instantly.

## What Does It Do?

The HPV Medical Assistant is like having a medical expert available 24/7. Simply ask questions about HPV, and the chatbot provides clear, evidence-based answers drawn from 11 peer-reviewed research papers. Every answer includes citations so you can verify the information.

### When You First Launch
![HPV Assistant Launch Screen](https://github.com/Maherjerry/hpv-medical-assistant/blob/main/document-chat-rag/images/chatbot_launch.png)
*The chatbot welcomes you with quick-access buttons for common questions*

### During Use
![HPV Assistant In Use](https://github.com/Maherjerry/hpv-medical-assistant/blob/main/document-chat-rag/images/chatbot_usage.png)
*The system shows which documents it's using and provides precise, cited answers*

## Project Structure

```
HPV Medical Assistant/
├── document-chat-rag/           # Main chatbot application
│   ├── hpv_medical_assistant.py # The chatbot interface
│   ├── documents/               # 11 research papers (knowledge base)
│   ├── images/                  # MRC logo and branding
│   └── utils/                   # Background processing tools
├── launch_hpv_assistant.bat     # Windows launcher (double-click to start)
└── README.md                    # This guide
```

## How to Get Started

### What You Need
- A computer with Python 3.8 or newer
- An OpenAI API key (sign up at [OpenAI Platform](https://platform.openai.com/))
- Windows 10/11 (for easy launcher)


### Manual Setup (For Advanced Users)

If the launcher doesn't work, follow these steps:

```powershell
# Navigate to project folder
cd "HPV Chatbot App"

# Install required packages
pip install -r document-chat-rag/requirements.txt

# Set your API key
$env:OPENAI_API_KEY="your-api-key-here"

# Run the chatbot
cd document-chat-rag
streamlit run hpv_medical_assistant.py
```
## Important Medical Disclaimer

**Please Read:** This chatbot provides information for educational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider for medical concerns. If you think you have HPV or any health condition, see a doctor.

## Privacy & Security

Your privacy matters:
- All conversations stay on your computer (not stored on external servers)
- Your API key is stored securely
- No personal information is collected or transmitted
- Chat history is only saved in your browser session

---

## Looking Forward: Future Enhancements

We are continuously working to improve the HPV Medical Assistant. Here's what we're planning:

### 1. Easier Access for Everyone

**Messaging Platform Integration**
- Deploy on **WhatsApp** for instant access without installing apps
- Add **Facebook Messenger** support for wider reach
- Enable **Telegram** chatbot for tech-savvy users
- **Why:** Make the chatbot accessible where people already communicate

### 2. Multilingual Support

**Local Language Integration**
- Add support for local Gambian languages (Mandinka, Wolof, Fula)
- Include French for West African French-speaking countries
- Support Arabic for North African regions
- **Why:** Break language barriers to health information

### 3. Voice Capabilities

**Voice Input & Output**
- Speak your questions instead of typing
- Hear responses read aloud
- Support for low-literacy populations
- **Why:** Make health information accessible to everyone, regardless of literacy level

### Smarter & More Personalized

**Knowledge Graph Integration**
- Track relationships between symptoms, treatments, and outcomes
- Provide more contextual and personalized responses
- Learn from interactions to improve over time (while maintaining privacy)
- Understand complex multi-part questions better
- **Why:** Provide more accurate, context-aware medical information

### 4. Expanded Healthcare Services

**Patient Care Features**
- Daily health tips and reminders
- Preventive care recommendations
- Appointment booking with local healthcare facilities
- Follow-up reminders for vaccinations and screenings
- **Why:** Move from information to actionable healthcare support

### 5. Multi-Disease Platform

**Beyond HPV**
- Expand to **Malaria** information and prevention
- Add **Tuberculosis (TB)** screening and treatment guidance
- Include **Diabetes** management and lifestyle recommendations
- Support **Cancer** awareness and early detection information
- **Why:** Create a comprehensive health information platform for common diseases in The Gambia and West Africa

### 6. Enterprise-Grade Infrastructure

**Scalability & Security**
- Enhanced security measures for healthcare data
- Scalable cloud infrastructure to handle millions of users
- Offline mode for areas with poor internet connectivity
- HIPAA/GDPR compliance for international use
- Multi-tenant architecture for other health institutions
- **Why:** Make the system production-ready for national and regional deployment

### 7. Research & Analytics

**Impact Measurement**
- Anonymous usage analytics to understand health information needs
- Identify knowledge gaps in public health awareness
- Generate insights for healthcare policy makers
- Track effectiveness of health education campaigns
- **Why:** Use data to improve public health strategies

---

**Developed at MRC Unit The Gambia at LSHTM**  
**Institution:** Medical Research Council Unit The Gambia at London School of Hygiene & Tropical Medicine  
**Contact:** muhabah@mrc.gm  
**Repository:** github.com/Maherjerry/hpv-medical-assistant

*Last updated: January 2025*
