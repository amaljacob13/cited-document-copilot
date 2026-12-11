# 📚 Cited Document Q&A Copilot (Agentic RAG)

An intelligent document question-answering system that provides **verifiable citations** with exact page numbers from PDF documents. Built with agentic RAG architecture using LangGraph, this system prioritizes accuracy and refuses to hallucinate when information is insufficient.

## 🎯 Key Features

- **📄 PDF Document Processing**: Upload and process dense PDFs and technical manuals
- **🔍 Intelligent Retrieval**: Extract text, tables, and preserve exact page numbers
- **🤖 Agentic RAG**: Multi-step reasoning using LangGraph for complex queries
- **✅ Citation Verification**: Every answer includes verifiable page citations
- **🛡️ Hallucination Guardrails**: Evidence verification and confidence scoring
- **📌 Exact Page References**: Direct mapping to source document pages
- **🚫 Honest Uncertainty**: Refuses to guess when documents lack sufficient information

## 🏗️ Architecture

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **LLM** | Ollama (Llama 3.1 8B) | Local language model inference |
| **Framework** | LangGraph | Agentic workflow orchestration |
| **Vector DB** | ChromaDB | Semantic search and embeddings |
| **Document DB** | MongoDB | Document metadata and query history |
| **PDF Processing** | PyMuPDF | Text extraction with page mapping |
| **API** | FastAPI | RESTful API backend |
| **Frontend** | React + Vite | *(Planned)* User interface |

### System Components

```
document-copilot/
├── backend/
│   ├── agent/           # LangGraph agent implementation
│   ├── api/             # FastAPI routes and endpoints
│   ├── database/        # MongoDB and ChromaDB connections
│   ├── guardrails/      # Hallucination detection and verification
│   ├── ingestion/       # PDF processing and embedding pipeline
│   └── retrieval/       # Vector search and retrieval logic
├── uploads/             # Uploaded PDF storage
├── data/                # ChromaDB persistence
└── logs/                # Application logs
```

## 🚀 Setup Instructions

### Prerequisites

Ensure you have the following installed:

- **Python 3.12+**
- **Ollama** (with Llama 3.1 8B model)
- **MongoDB** (local or cloud instance)
- **Git** (for version control)

### 1. Verify Ollama Installation

```bash
# Check Ollama is running
ollama --version

# Pull the required model
ollama pull llama3.1:8b

# Test the model
ollama run llama3.1:8b "Hello, how are you?"
```

### 2. Clone and Setup Project

```bash
# Navigate to project directory
cd document-copilot

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy environment template
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# Edit .env with your configuration
# Update MongoDB URI, Ollama settings, etc.
```

### 4. Create Required Directories

```bash
# Create data directories
mkdir data logs

# Create uploads directory (if not exists)
mkdir uploads
```

### 5. Verify MongoDB Connection

```bash
# Start MongoDB (if local)
# Windows (if installed as service): automatically running
# Linux/Mac: mongod --dbpath /path/to/data

# Or use MongoDB Atlas (cloud) - update MONGODB_URI in .env
```

## 🔧 Configuration

Key environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_BASE_URL` | Ollama API endpoint | `http://localhost:11434` |
| `OLLAMA_MODEL` | Model to use | `llama3.1:8b` |
| `MONGODB_URI` | MongoDB connection string | `mongodb://localhost:27017/` |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB storage path | `./data/chroma` |
| `UPLOAD_DIRECTORY` | PDF upload location | `./uploads` |
| `API_PORT` | FastAPI server port | `8000` |

## 📖 Usage

### Starting the Backend Server

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Run the FastAPI server (once implemented)
uvicorn backend.api.main:app --reload --port 8000
```

### API Endpoints (Planned)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/upload` | POST | Upload PDF document |
| `/api/v1/query` | POST | Ask question about documents |
| `/api/v1/documents` | GET | List uploaded documents |
| `/api/v1/documents/{id}` | GET | Get document details |
| `/api/v1/documents/{id}` | DELETE | Delete document |
| `/health` | GET | Health check |

## 🧪 Testing

```bash
# Run tests (once implemented)
pytest tests/ -v

# Run with coverage
pytest --cov=backend tests/
```

## 🛡️ Guardrails Implementation

### Evidence Verification
- **Source Attribution**: Every answer traced to specific pages
- **Confidence Scoring**: Numerical confidence for each answer
- **Citation Verification**: Validates retrieved chunks match answer

### Hallucination Detection
- **Grounding Check**: Ensures answer is derived from retrieved context
- **Contradiction Detection**: Flags inconsistencies in evidence
- **Uncertainty Handling**: Returns "insufficient information" when appropriate

## 📊 RAG Pipeline Flow

```
1. Document Upload
   └─> PDF Processing (PyMuPDF)
       └─> Text Extraction + Page Mapping
           └─> Chunking with Metadata
               └─> Embedding Generation
                   └─> Store in ChromaDB + MongoDB

2. Query Processing (Agentic RAG)
   └─> Query Understanding (LangGraph Agent)
       └─> Retrieval Planning
           └─> Vector Search (ChromaDB)
               └─> Evidence Collection
                   └─> Answer Generation (Ollama)
                       └─> Citation Verification
                           └─> Response with Page Citations
```

## 🗺️ Development Roadmap

### Phase 1: Foundation ✅
- [x] Project structure setup
- [x] Environment configuration
- [x] Dependencies installation
- [x] Documentation

### Phase 2: Core Backend (In Progress)
- [ ] PDF ingestion pipeline
- [ ] ChromaDB integration
- [ ] MongoDB document storage
- [ ] Text chunking with page tracking

### Phase 3: Agentic RAG
- [ ] LangGraph agent implementation
- [ ] Multi-step reasoning workflow
- [ ] Query decomposition
- [ ] Evidence aggregation

### Phase 4: Guardrails
- [ ] Hallucination detection
- [ ] Citation verification
- [ ] Confidence scoring
- [ ] Evidence validation

### Phase 5: API Layer
- [ ] FastAPI endpoints
- [ ] Upload handling
- [ ] Query processing
- [ ] Response formatting

### Phase 6: Frontend
- [ ] React + Vite setup
- [ ] Upload interface
- [ ] Chat interface
- [ ] Citation display

## 🤝 Contributing

This is a personal project. Contributions, suggestions, and feedback are welcome!

## 📝 License

This project is for educational and research purposes.

## 🔗 Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Ollama Documentation](https://ollama.ai/docs)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 📧 Contact

For questions or issues, please open an issue in the repository.

---

**Built with ❤️ using local LLMs for privacy and control**
