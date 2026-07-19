# 🏥 Healthcare Clinic Support Assistant

A powerful Streamlit-powered intelligent assistant for healthcare clinics featuring AI agents for patient support, appointment scheduling, and medical information management.

## 📸 Screenshots

*[Add screenshots here after deployment]*

## ✨ Features

### 🤖 AI-Powered Features
- **Intelligent Patient Support** - AI-powered chat assistant for patient queries
- **Smart Appointment Scheduling** - Automated appointment management
- **Medical Information Retrieval** - Quick access to medical information
- **Clinic Analytics Dashboard** - Real-time clinic performance metrics

### 🎯 Core Capabilities
- 📅 **Appointment Management** - Schedule, reschedule, and cancel appointments
- 📋 **Patient Records** - Secure patient data management
- 💊 **Medication Information** - Drug information and interactions
- 🔍 **Smart Search** - Intelligent medical information retrieval
- 📊 **Analytics** - Clinic performance and patient statistics
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile

### 🚀 Technical Features
- **Multi-Agent Architecture** - Specialized AI agents for different tasks
- **RAG Pipeline** - Retrieval-Augmented Generation for accurate responses
- **Streamlit UI** - Beautiful, intuitive interface
- **SQLite Database** - Lightweight, reliable data storage
- **ChromaDB Integration** - Vector database for semantic search
- **Groq LLaMA 3.3** - State-of-the-art language model

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Chat UI   │  │  Dashboard  │  │  Analytics          │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                      Agent Orchestrator                     │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Smart Routing & Agent Coordination                   │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────┬──────────────┬──────────────┬───────────────────┘
           │              │              │
┌──────────▼──────────┐ ┌─▼───────────┐ ┌▼───────────────────┐
│    Patient Agent    │ │ Appointment │ │  Medical Agent    │
│    (Patient Chat)   │ │   Agent     │ │  (Info Retrieval) │
└─────────────────────┘ └─────────────┘ └────────────────────┘
           │              │              │
┌──────────▼──────────────▼──────────────▼───────────────────┐
│                   RAG Pipeline & Database                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  ChromaDB   │  │   SQLite   │  │  Document Store     │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

### Core Technologies
- **Frontend**: Streamlit 1.35+
- **LLM**: Groq LLaMA 3.3 70B & LLaMA 3.1 8B
- **Framework**: Python 3.12+
- **Database**: SQLite, ChromaDB
- **Vector Search**: ChromaDB with embeddings

### Key Libraries
- `streamlit` - Web interface
- `groq` - AI language model
- `chromadb` - Vector database
- `python-dotenv` - Environment management
- `requests` - API calls
- `pandas` - Data manipulation
- `plotly` - Analytics visualizations

### APIs & Services
- **Groq API** - LLM inference
- **Hugging Face** - Model embeddings
- **News API** - Medical news (optional)
- **Weather API** - Clinic weather updates (optional)

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yousafsheikh0303-dot/clinic-assistant.git
cd clinic-assistant
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your API keys
nano .env  # or use any text editor
```

### 5. Configure API Keys

Create a `.env` file in the project root:

```env
# ========================================
# Healthcare Clinic Support Assistant
# Environment Variables
# ========================================

# Required - Get from https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here

# Optional - Get from https://huggingface.co/settings/tokens
HF_TOKEN=your_huggingface_token_here

# Optional - For news features (https://newsapi.org)
NEWS_API_KEY=your_newsapi_key_here

# Optional - For weather features (https://rapidapi.com)
RAPIDAPI_KEY=your_rapidapi_key_here
```

### 6. Initialize Database

The database will be created automatically when you run the app.

## 🚀 Running the Application

### Streamlit Web Interface (Recommended)

```bash
streamlit run streamlit_app.py
```

Open your browser to: `http://localhost:8501`

### Command Line Interface

```bash
python main.py
```

## 📁 Project Structure

```
clinic_assistant/
├── streamlit_app.py          # Main Streamlit application
├── main.py                   # CLI entry point
├── agent_graph.py            # Agent orchestration
├── rag_pipeline.py           # RAG implementation
├── tools.py                  # Utility functions
├── utils.py                  # Helper functions
├── safety.py                 # Safety checks
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── README.md                 # Documentation
│
├── docs/                     # Documentation
│   ├── api.md               # API documentation
│   └── guides/              # User guides
│
├── chroma_db/               # Vector database (auto-created)
│   └── (ChromaDB files)
│
├── .vscode/                 # VS Code settings (optional)
│   └── settings.json
│
└── venv/                    # Virtual environment (ignored by git)
```

## 💡 Usage Examples

### Patient Support
```python
# Ask about symptoms
"Can you help me with headache symptoms?"
"Explain the side effects of this medication"
"What are the symptoms of diabetes?"
```

### Appointment Management
```python
# Manage appointments
"Schedule an appointment for tomorrow"
"When is my next appointment?"
"Cancel my appointment"
"Reschedule my appointment to 2 PM"
```

### Medical Information
```python
# Get medical information
"What is blood pressure?"
"Explain insulin resistance"
"What is the normal heart rate?"
```

### Analytics
```python
# View analytics
"Show me patient statistics"
"Display appointment trends"
"Analyze clinic performance"
```

## 🧠 Agent Architecture

### 1. Patient Agent
- Handles patient queries
- Provides medical information
- Emergency protocols

### 2. Appointment Agent
- Schedules appointments
- Manages scheduling conflicts
- Sends reminders

### 3. Medical Agent
- Retrieves medical information
- Drug interaction checks
- Symptom analysis

### 4. Analytics Agent
- Performance metrics
- Patient statistics
- Trend analysis

## 📊 Database Schema

### Patients Table
```sql
CREATE TABLE patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    contact TEXT,
    medical_history TEXT,
    created_at TIMESTAMP
);
```

### Appointments Table
```sql
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    appointment_date DATE,
    appointment_time TIME,
    reason TEXT,
    status TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
);
```

### Medical Records Table
```sql
CREATE TABLE medical_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    diagnosis TEXT,
    prescription TEXT,
    notes TEXT,
    date TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
);
```

## 🔒 Security Features

- 🔐 **API Key Management** - Secure environment variables
- 🛡️ **Input Sanitization** - Protection against injection attacks
- 📝 **Audit Logging** - All actions are logged
- 👤 **User Authentication** - (Coming soon)
- 🔑 **Role-Based Access** - Different user permissions

## 🧪 Testing

### Run Tests
```bash
# Run all tests
python -m pytest

# Run specific test
python -m pytest tests/test_agent.py

# Run with coverage
python -m pytest --cov=. tests/
```

### Test Structure
```
tests/
├── test_agents.py
├── test_database.py
├── test_tools.py
└── test_rag.py
```

## 📈 Performance Optimization

### Cache Management
```python
# Streamlit caching
@st.cache_data(ttl=3600)
def get_patient_data(patient_id):
    # Expensive database query
    return data
```

### Async Operations
```python
# Async API calls
async def fetch_medical_data(query):
    # Non-blocking operations
    return result
```

### Batch Processing
```python
# Process multiple patients at once
batch_process_patients(patient_ids)
```

## 🚀 Deployment

### Deploy to Streamlit Cloud

1. Push your code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select `clinic-assistant`
5. Set main file to `streamlit_app.py`
6. Add secrets in Streamlit Cloud:
   ```toml
   GROQ_API_KEY = "your_key_here"
   HF_TOKEN = "your_token_here"
   ```
7. Click Deploy

### Deploy to Local Server
```bash
# Production deployment
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
```

### Docker Deployment
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
# Build and run
docker build -t clinic-assistant .
docker run -p 8501:8501 clinic-assistant
```

## 🤝 Contributing

### How to Contribute

1. **Fork the Repository**
   ```bash
   git clone https://github.com/your-username/clinic-assistant.git
   ```

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make Changes**
   - Write clean, documented code
   - Add tests for new features
   - Update documentation

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "Add amazing feature"
   ```

5. **Push to Branch**
   ```bash
   git push origin feature/amazing-feature
   ```

6. **Open a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Describe your changes

### Development Guidelines

#### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Write docstrings
- Keep functions focused

#### Testing
- Write unit tests
- Test edge cases
- Maintain test coverage

#### Documentation
- Update README
- Add inline comments
- Update API docs

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

### Libraries & Frameworks
- [Streamlit](https://streamlit.io/) - Beautiful web interface
- [Groq](https://groq.com/) - Fast, free LLaMA API
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [SQLite](https://www.sqlite.org/) - Lightweight database

### API Services
- [Hugging Face](https://huggingface.co/) - Model embeddings
- [NewsAPI](https://newsapi.org/) - Medical news
- [RapidAPI Weather](https://rapidapi.com/weatherapi) - Weather data

### Contributors
- All contributors who have helped make this project better

## 📞 Support & Contact

### Issues & Bug Reports
- Open an issue on [GitHub Issues](https://github.com/yousafsheikh0303-dot/clinic-assistant/issues)

### Questions & Discussions
- Start a [GitHub Discussion](https://github.com/yousafsheikh0303-dot/clinic-assistant/discussions)

### Contact
- **Author**: Muhammad Yousaf
- **GitHub**: [@yousafsheikh0303-dot](https://github.com/yousafsheikh0303-dot)
- **Email**: yousafsheikh0303@gmail.com

## 🎯 Roadmap

### Phase 1: Core Features ✅
- [x] Basic chat interface
- [x] AI agent integration
- [x] SQLite database
- [x] Environment setup

### Phase 2: Enhanced Features 🚧
- [ ] User authentication
- [ ] Appointment scheduling
- [ ] Patient records
- [ ] Analytics dashboard

### Phase 3: Advanced Features 📋
- [ ] Voice interface
- [ ] Mobile app
- [ ] API integration
- [ ] Multi-tenant support

### Phase 4: Production Ready 🚀
- [ ] Docker deployment
- [ ] CI/CD pipeline
- [ ] Performance optimization
- [ ] Security hardening

## 🏆 Badges

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/yousafsheikh0303-dot/clinic-assistant)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/yousafsheikh0303-dot/clinic-assistant)](https://github.com/yousafsheikh0303-dot/clinic-assistant/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/yousafsheikh0303-dot/clinic-assistant)](https://github.com/yousafsheikh0303-dot/clinic-assistant/network)
[![GitHub issues](https://img.shields.io/github/issues/yousafsheikh0303-dot/clinic-assistant)](https://github.com/yousafsheikh0303-dot/clinic-assistant/issues)

## 💬 Final Notes

This project is designed to be:
- **Scalable** - Add new features easily
- **Maintainable** - Clean, documented code
- **Secure** - Best practices for security
- **User-Friendly** - Intuitive interface

---

**Made with ❤️ by Muhammad Yousaf**

**⭐ Star this repository if you find it helpful!**
