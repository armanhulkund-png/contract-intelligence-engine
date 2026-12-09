# Contract Intelligence Engine

An AI-powered application that helps users analyze contracts, identify potential risks, ask questions about documents, compare agreements, track obligations, and generate PDF reports.

## Features

- **Document Upload:** Upload PDF and DOCX contracts.
- **Contract Analysis:** Extract parties, clauses, potential risks, and missing information.
- **AI-Powered Analysis:** Use Groq and Google Gemini.
- **Contract Q&A (RAG):** Ask questions about uploaded contracts and retrieve relevant document passages.
- **Contract Comparison:** Compare two contracts and identify clause differences.
- **Obligation Tracking:** Extract obligations, responsible parties, due dates, and risk levels.
- **PDF Reports:** Generate downloadable contract analysis reports.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Streamlit |
| AI Providers | Groq, Google Gemini |
| Data Validation | Pydantic |
| Document Processing | PyMuPDF, python-docx |
| Embeddings | Google Gemini |
| Vector Retrieval | Cosine similarity |
| Storage | JSON |
| PDF Generation | ReportLab |
| Testing | Pytest |

## Project Structure

```text
contract-intelligence-engine/
├── app/
│   ├── api/
│   ├── core/
│   ├── services/
│   └── main.py
├── frontend/
│   └── app.py
├── tests/
├── storage/
├── uploads/
├── reports/
├── .env.example
├── .gitignore
├── requirements.txt
├── start_app.bat
└── README.md
```

## Requirements

- Python 3.10 or later
- Git
- Groq API key
- Google Gemini API key

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/armanhulkund-png/contract-intelligence-engine.git
cd contract-intelligence-engine
```

### 2. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Open `.env` and enter your own API keys:

```env
APP_NAME=Contract Intelligence Engine
APP_VERSION=0.1.0
DEBUG=False

GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key

GROQ_MODEL=openai/gpt-oss-20b
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never commit your `.env` file or publish API keys.

## Running the Application

### Option 1: Windows launcher

Double-click:

```text
start_app.bat
```

It starts the FastAPI backend and Streamlit frontend.

### Option 2: Run manually

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

In a second terminal, activate the environment and start the frontend:

```powershell
.\venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

## Application URLs

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://127.0.0.1:8000 |
| Swagger API Documentation | http://127.0.0.1:8000/docs |

## Running Tests

Run the test suite:

```powershell
python -m pytest -q
```

Latest local test result: **71 passed**.

## Architecture Overview

1. Users upload PDF or DOCX contracts through Streamlit.
2. FastAPI processes the documents and extracts their text.
3. AI providers analyze contract clauses and identify potential risks.
4. Gemini embeddings support semantic retrieval for contract questions.
5. The comparison and obligation services process contract information.
6. ReportLab generates downloadable PDF reports.

## Important Notes

- This project is currently designed as a local application.
- JSON-based storage is used for document metadata and embeddings.
- API keys must be supplied by the user.
- AI-generated results should be reviewed by a qualified professional.
- This project is not a substitute for legal advice.
- Authentication, multi-user isolation, production database storage, and production deployment security are not yet implemented.

## Future Improvements

- PostgreSQL and pgvector integration.
- User authentication and access control.
- Multi-user document isolation.
- Improved semantic clause matching.
- More advanced obligation and deadline management.
- Cloud deployment and usage monitoring.

## Project Status

Core backend features and the local Streamlit interface have been implemented. The current automated test suite passes locally.

---

**Built as an AI engineering portfolio project.**
