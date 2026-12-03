# RAGProductionApp

A production-oriented **Retrieval-Augmented Generation (RAG) application** built with Python, Ollama, Qdrant, FastAPI, Streamlit, and Inngest. Upload PDF documents and ask questions about their content using locally hosted AI models.

The project is designed to run with local LLMs through Ollama, reducing dependency on paid AI APIs.

## Overview

RAGProductionApp combines document ingestion, vector search, and local LLM-based answer generation into a single workflow.

### Key Features

- **PDF ingestion** – Upload PDF documents for processing.
- **Semantic search** – Retrieve relevant document chunks using vector embeddings.
- **Local AI inference** – Generate responses using Ollama-hosted models.
- **Vector database** – Store and retrieve embeddings using Qdrant.
- **Workflow orchestration** – Process ingestion and query workflows with Inngest.
- **API backend** – FastAPI provides the backend application.
- **Interactive UI** – Streamlit provides a user-friendly interface.
- **Containerization** – Docker support for application deployment.
- **Local-first architecture** – Designed to work with locally hosted models.

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit UI]
    B --> C[FastAPI Backend]
    C --> D[Inngest Workflows]

    D --> E[PDF Ingestion]
    E --> F[Document Chunking]
    F --> G[Ollama Embeddings]
    G --> H[Qdrant Vector Database]

    D --> I[Question Processing]
    I --> J[Query Embedding]
    J --> H

    H --> K[Relevant Context Retrieval]
    K --> L[Ollama LLM]
    L --> M[Generated Answer]
    M --> B
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| LLM Runtime | Ollama |
| Chat Model | Qwen3 4B Instruct |
| Embedding Model | nomic-embed-text |
| Vector Database | Qdrant |
| Backend API | FastAPI |
| Frontend | Streamlit |
| Workflow Orchestration | Inngest |
| Dependency Management | uv |
| Containerization | Docker |

## Project Structure

```text
RAGProductionApp/
├── src/
│   └── ragproductionapp/
│       └── __init__.py
├── .dockerignore
├── .gitignore
├── .python-version
├── Dockerfile
├── README.md
├── custom_types.py
├── data_loader.py
├── main.py
├── pyproject.toml
├── streamlit_app.py
├── uv.lock
└── vector_db.py
```

## Prerequisites

Install the following before running the application:

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Ollama](https://ollama.com/)
- Git

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Keerthanareddy1106/RAGProductionApp.git
cd RAGProductionApp
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Install and Pull Ollama Models

Start Ollama and pull the required models:

```bash
ollama pull qwen3:4b-instruct
ollama pull nomic-embed-text
```

Verify the installed models:

```bash
ollama list
```

### 4. Start Qdrant

Start Docker Desktop, then run Qdrant:

```bash
docker run -d --name qdrantRagDb -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

Qdrant dashboard:

http://localhost:6333/dashboard

### 5. Configure Environment Variables

Create a `.env` file in the project root. Configure the environment variables expected by the application, including the Ollama endpoint and Inngest development server endpoint.

For Docker-based application execution, the Ollama endpoint may use:

```env
OPENAI_BASE_URL=http://host.docker.internal:11434/v1
INNGEST_DEV=http://host.docker.internal:8288
```

Use the values appropriate for your execution environment. Do not commit `.env` files or credentials to GitHub.

### 6. Start Inngest

Start the Inngest development server and ensure it is accessible to the application.

Inngest development dashboard:

http://localhost:8288

### 7. Run the Backend

Start the FastAPI application:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

Backend URL:

http://localhost:8000

### 8. Run the Streamlit Frontend

Open a separate terminal in the project directory:

```bash
uv run streamlit run streamlit_app.py
```

Frontend URL:

http://localhost:8501

## How It Works

1. Upload a PDF document through the Streamlit interface.
2. The ingestion workflow extracts the document content.
3. The content is split into smaller chunks.
4. Ollama generates vector embeddings for the chunks.
5. The embeddings are stored in Qdrant.
6. A user submits a question about the uploaded document.
7. The query is converted into an embedding.
8. Qdrant retrieves semantically relevant document chunks.
9. The retrieved context is passed to the local LLM.
10. The LLM generates a response based on the retrieved context.

## Configuration

The application uses environment variables and local model configuration to manage its runtime settings.

| Setting | Purpose |
|---|---|
| `OPENAI_BASE_URL` | Ollama-compatible API endpoint |
| `INNGEST_DEV` | Inngest development server endpoint |
| `EMBEDDING_MODEL` | Embedding model used for document vectors |
| `LLM_MODEL` | Chat model used for response generation |

Check the source code for the exact configuration names and defaults used by each component.

## Future Enhancements

- Improved retrieval accuracy and ranking
- Document-level metadata filtering
- Conversation history and memory
- Retrieval evaluation metrics
- Authentication and authorization
- Production deployment configuration
- Automated testing and CI/CD



## Author

**Keerthanareddy1106**

GitHub: [Keerthanareddy1106](https://github.com/Keerthanareddy1106)

## Repository

[View RAGProductionApp on GitHub](https://github.com/Keerthanareddy1106/RAGProductionApp)
