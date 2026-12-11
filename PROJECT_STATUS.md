# Project: Cited Document Copilot

## Project Goal

Build an AI-powered document Q&A system that answers questions from uploaded PDFs, provides verifiable page citations, and refuses to guess when evidence is insufficient.

**Core Principle**: Local-first, free, and privacy-focused RAG system using Ollama for all LLM operations.

## Completed Phases

### Phase 1 — Project Setup
- Python 3.12.10 virtual environment
- Dependencies and project folder structure
- Ollama installed
- **Status**: ✅ Complete

### Phase 2 — PDF Ingestion
- PyMuPDF PDF text extraction
- Page-level metadata
- PDF processing and tests
- **Status**: ✅ Complete

### Phase 3 — Chunking, Embeddings and ChromaDB
- Text chunking
- Ollama embeddings using nomic-embed-text
- ChromaDB vector storage
- Semantic search implementation
- **Status**: ✅ Complete

### Phase 4 — LangGraph RAG Agent
- RAGAgent implemented with LangGraph workflow
- Ollama llama3.1:8b integration
- Evidence sufficiency checks
- Citation and response models (Citation, RAGQuery, RAGResponse)
- Python import errors fixed (standardized to absolute imports from `backend` package)
- Unit tests: 5 passed, 0 failed
- Phase 4 verification script passed
- Sample PDF successfully processed: 5 pages, 5 chunks indexed
- Ollama embedding connection verified
- **Status**: ✅ Complete (imports verified, awaiting end-to-end testing)

## Current Known Issue

**Semantic search results show relevance scores of 0.000** despite retrieving seemingly relevant chunks.

This must be investigated before relying on Phase 4's minimum relevance threshold of 0.5.

The complete RAG question-answering workflow with a real indexed document still needs end-to-end verification.

## Technology Stack

### Core Stack (Installed & Verified)
- **Python**: 3.12.10 ✅
- **Ollama**: Local LLM inference ✅
  - **llama3.1:8b** (4.9 GB) - Answer generation ✅
  - **nomic-embed-text** (274 MB) - Embeddings ✅
- **LangGraph**: 1.3.2 - Workflow orchestration ✅
- **LangChain**: 1.6.0 - LLM integration layer ✅
- **ChromaDB**: 1.5.9 - Vector database ✅
- **PyMuPDF**: 2.2 - PDF text extraction ✅

### Installed (Ready for Future Phases)
- **FastAPI**: 0.167.0 - Backend API (Phase 5)
- **PyMongo**: 4.20.3 - MongoDB driver (Phase 6)
- **Uvicorn**: 0.56.0 - ASGI server (Phase 5)

### Planned
- **MongoDB**: User and document metadata (Phase 6)
- **React + Vite**: Frontend UI (Phase 7)

## Local Environment

- **Project directory**: `c:\Users\Amal Jacob\OneDrive\Desktop\document-copilot`
- **Virtual environment**: `venv/`
- **Vector database**: `data/chroma/`
- **PDF uploads**: `uploads/`
- **Logs**: `logs/`
- **GitHub repository**: https://github.com/amaljacob13/cited-document-copilot
- **Git branch**: `main`

## Project Structure

```
document-copilot/
├── backend/                    # Main Python package
│   ├── __init__.py
│   ├── agent/                 # Phase 4: RAG Agent
│   │   ├── __init__.py
│   │   ├── rag_agent.py       # LangGraph RAG implementation
│   │   └── models.py          # Citation, RAGQuery, RAGResponse
│   ├── database/              # Phase 3: ChromaDB integration
│   │   ├── __init__.py
│   │   ├── chroma_manager.py
│   │   └── models.py
│   ├── ingestion/             # Phase 2: PDF processing
│   │   ├── __init__.py
│   │   ├── pdf_processor.py
│   │   └── chunking.py
│   ├── retrieval/             # Phase 3: Search & ranking
│   ├── api/                   # (Future: FastAPI endpoints)
│   └── guardrails/            # (Future: Safety checks)
├── tests/                     # Unit & integration tests
├── examples/                  # Example scripts
├── data/                      # ChromaDB storage
├── uploads/                   # PDF uploads
├── logs/                      # Application logs
├── venv/                      # Python virtual environment
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
└── PROJECT_STATUS.md         # This file
```

## Key Files and Modules

### Phase 4 RAG Agent
- `backend/agent/rag_agent.py`: LangGraph workflow with 4 nodes
  - retrieve_chunks
  - check_evidence
  - generate_answer
  - generate_insufficient_response
- `backend/agent/models.py`: Data models
  - `Citation(document_name, page_number, relevance_score)`
  - `RAGQuery(question, document_id, max_chunks, min_relevance)`
  - `RAGResponse(query, answer, citations, has_sufficient_evidence, ...)`

### Phase 3 ChromaDB
- `backend/database/chroma_manager.py`: ChromaManager class
- `backend/database/models.py`: DocumentChunk, ChunkMetadata, EmbeddingResult

### Phase 2 Ingestion
- `backend/ingestion/pdf_processor.py`: PDF text extraction
- `backend/ingestion/chunking.py`: Text chunking logic

### Tests
- `tests/test_rag_agent.py`: Unit tests (5 tests passing)
- `tests/test_rag_agent_integration.py`: Integration tests
- `examples/query_documents.py`: Interactive Q&A script
- `verify_phase4.py`: Phase 4 verification script

## Import Convention

**Critical**: The project uses standardized Python imports with `backend` as the package root.

### In module files:
```python
from backend.agent import RAGAgent
from backend.database import ChromaManager
from backend.agent.models import Citation, RAGQuery, RAGResponse
```

### In test/example scripts:
```python
import sys
sys.path.insert(0, '.')  # Add project root to path

from backend.agent import RAGAgent
```

### In __init__.py files only:
```python
from .rag_agent import RAGAgent  # Relative imports OK here
```

## Pending Phases

### Immediate Priority

1. **Investigate and fix ChromaDB relevance score calculation**
   - Scores currently returning 0.000
   - Verify distance metric configuration
   - Test with known relevant/irrelevant queries

2. **Verify semantic search scores and ranking**
   - Confirm chunks are ranked by relevance
   - Validate min_relevance_score threshold (currently 0.5)

3. **Test actual questions through the LangGraph RAG agent**
   - Run end-to-end query: Question → Retrieval → Answer → Citations
   - Verify LLM answer generation works
   - Ensure Ollama llama3.1:8b is running

4. **Verify correct PDF page citations**
   - Confirm citations include correct document names
   - Validate page numbers match source PDFs
   - Test citation formatting

5. **Test insufficient-evidence refusal**
   - Verify agent refuses to answer when relevance < threshold
   - Check generated refusal messages
   - Validate has_sufficient_evidence flag

### Phase 5 — FastAPI Backend

- RESTful API endpoints
- Document upload endpoint
- Query/chat endpoint
- Document listing and management
- CORS configuration
- API documentation (Swagger/OpenAPI)

### Phase 6 — MongoDB Integration

- User management
- Document metadata storage
- Chat history persistence
- Session management
- Database schema design

### Phase 7 — React + Vite Frontend

- Document upload interface
- Chat/Q&A interface
- Citation display with page references
- Document viewer integration
- Responsive UI design

### Phase 8 — Security, Guardrails & Testing

- Input validation and sanitization
- Rate limiting
- Authentication and authorization
- Content filtering
- Comprehensive test suite
- Load testing
- Security audit
- Final integration testing
- Deployment preparation

## Running the Project

### Prerequisites ✅ VERIFIED
1. ✅ Python 3.12.10 installed
2. ✅ Ollama installed with models:
   - ✅ llama3.1:8b (4.9 GB)
   - ✅ nomic-embed-text (274 MB)
3. ✅ Virtual environment created: `venv/`
4. ✅ All dependencies installed (see requirements.txt)

### Quick Commands

```bash
# Activate virtual environment
venv\Scripts\activate

# Run Phase 4 verification
python verify_phase4.py

# Run unit tests
python tests/test_rag_agent.py

# Run example query script (after indexing documents)
python examples/query_documents.py

# Index a PDF document (use existing Phase 2-3 scripts)
python -c "from backend.ingestion import PDFProcessor; from backend.database import ChromaManager; ..."
```

### Testing Import Fix
The import standardization is verified with:
```bash
python test_with_file_output.py
```
Expected output: "✓✓✓ ALL TESTS PASSED ✓✓✓"

## Important Development Instructions

### Critical Rules
1. **NEVER recreate the project from scratch** — All phases are complete and working
2. **Inspect existing files before making changes** — Use read tools to understand current code
3. **Preserve completed phases** — Phases 1-4 are done, don't modify unnecessarily
4. **Do not overwrite working code** — Only fix actual bugs or add new features
5. **Use existing local Ollama models** — Don't switch to cloud APIs
6. **Keep implementation free/local wherever possible** — Core principle of this project
7. **Test changes before claiming completion** — Run actual tests, not just syntax checks
8. **Explain errors and fixes clearly** — Document what broke and how it was fixed
9. **Work incrementally** — Small, verifiable changes are better than large rewrites
10. **Maintain this status file** — Update as progress changes

### Git Workflow
- Main development branch: `main`
- Commit frequently with clear messages
- Push to GitHub repository regularly
- `.env` files are gitignored (use `.env.example` as template)

### Code Style
- Follow existing patterns in the codebase
- Use type hints for function signatures
- Include docstrings for classes and functions
- Keep functions focused and single-purpose
- Use dataclasses for data models

## Known Working Commands

### Ollama (Already Configured)
```bash
ollama serve                    # Start Ollama server
ollama list                     # Verify models (both installed ✅)
# llama3.1:8b          4.9 GB    ✅
# nomic-embed-text     274 MB    ✅
```

### Python Environment
```bash
python --version               # Should show 3.12.10
pip list                       # Show installed packages
pip install -r requirements.txt  # Install dependencies
```

## Troubleshooting

### Import Errors
- **Issue**: `ImportError: attempted relative import beyond top-level package`
- **Fix**: Already resolved in Phase 4. Use absolute imports from `backend` package.
- **Verification**: Run `python test_with_file_output.py`

### Ollama Connection
- **Issue**: Cannot connect to Ollama
- **Fix**: Ensure `ollama serve` is running in another terminal
- **Default URL**: http://localhost:11434

### ChromaDB Issues
- **Issue**: Relevance scores are 0.000
- **Status**: Known issue, needs investigation
- **Next Step**: Check distance metric and embedding configuration

### Unicode Errors (Windows)
- **Issue**: Box-drawing characters fail on Windows cmd
- **Fix**: Already resolved in Phase 4. Use ASCII characters in output.

## Recent Changes

### December 11, 2026 - Phase 4 Import Fix
- Standardized all imports to use `backend` as package root
- Fixed 7 files with absolute import patterns
- Removed Unicode box-drawing characters for Windows compatibility
- All import tests passing (5/5)
- Verified with `test_with_file_output.py`

## Next Session Checklist

When continuing this project, the next developer should:

1. ✅ Read this PROJECT_STATUS.md file completely
2. ✅ Activate the virtual environment
3. ✅ Verify Ollama is running with required models
4. ✅ Run verification script: `python verify_phase4.py`
5. ⚠️ Investigate ChromaDB relevance score issue (priority)
6. ⚠️ Test end-to-end RAG workflow with real queries
7. ⚠️ Verify citation accuracy with actual PDFs
8. ⏳ Begin Phase 5 (FastAPI) only after resolving relevance scores

## Contact & Resources

- **GitHub**: https://github.com/amaljacob13/cited-document-copilot
- **Ollama Docs**: https://ollama.ai/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **ChromaDB Docs**: https://docs.trychroma.com/

---

## Quick Start for Next Session

```bash
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Verify Ollama is running
ollama list

# 3. If not running, start Ollama
ollama serve

# 4. Run verification
python test_with_file_output.py

# 5. Next priority: Fix relevance scores
# Investigate ChromaDB distance metric and scoring
```

---

**Last Updated**: December 11, 2026  
**Current Phase**: Phase 4 Complete (5/5 tests passing) ✅  
**Next Phase**: Fix relevance scoring → Phase 5 (FastAPI)  
**Critical Blocker**: ChromaDB relevance scores = 0.000 (must fix before Phase 5)
