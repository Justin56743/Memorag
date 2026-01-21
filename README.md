# Agentic RAG Application

A production-ready, agentic Retrieval-Augmented Generation (RAG) application where the entire app functions as an intelligent agent system.

## 🏗️ Architecture

The application operates as an autonomous multi-agent system with the following agent hierarchy:

- **Orchestrator Agent**: Main decision-making agent that coordinates all operations
- **Retrieval Agent**: Handles document search and re-ranking
- **Memory Agent**: Manages conversation history and user context
- **Response Agent**: Generates contextual responses using retrieved information
- **Reflection Agent**: Validates response quality and relevance

## 🚀 Features

### Agentic Capabilities
- Query understanding and intent classification
- Dynamic tool selection (retrieval, memory, direct response)
- Multi-step reasoning across documents
- Self-correction and response validation
- Adaptive behavior based on user feedback

### Advanced Retrieval Pipeline
1. **Initial Retrieval**: Semantic search using FAISS (top-20 to top-50 candidates)
2. **Re-Ranking Stage**: Apply re-ranker to get top-k (3-5) most relevant documents
3. **Context Optimization**: Sentence window retrieval and metadata filtering

### Long-Term Memory
- User management with profiles and preferences
- Conversation history storage in NeonDB (Postgres)
- Conversation summarization for long chats
- Personalized responses based on user context

## 📋 Prerequisites

- Python 3.10+
- NeonDB account (Postgres database)
- Google Gemini API key
- (Optional) Cohere API key for re-ranking

## 🛠️ Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd rag-agent-app
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your:
- `GEMINI_API_KEY`: Your Google Gemini API key
- `NEON_DATABASE_URL`: Your NeonDB connection string
- `COHERE_API_KEY`: (Optional) For Cohere re-ranking

### 5. Connect to NeonDB

**Quick Setup:**

1. Get your NeonDB connection string from the [NeonDB Dashboard](https://console.neon.tech/)
2. Add it to your `.env` file:
   ```env
   NEON_DATABASE_URL=postgresql://user:password@host.neon.tech/dbname?sslmode=require
   ```
3. Test the connection and initialize schema:
   ```bash
   python scripts/test_db_connection.py
   ```

**Detailed Setup Guide:** See [docs/NEONDB_SETUP.md](docs/NEONDB_SETUP.md) for complete instructions.

**Alternative:** You can also initialize the schema manually:
- Using psql: `psql $NEON_DATABASE_URL -f database/schema.sql`
- Using NeonDB SQL Editor: Copy and paste `database/schema.sql` content

### 6. Create Required Directories

```bash
mkdir -p indexes documents logs
```

## 🎯 Usage

### Run the Application

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

### Basic Workflow

1. **Select/Create User**: Choose a user from the sidebar or create a new one
2. **Upload Documents**: Upload PDF, DOCX, TXT, MD, or CSV files
3. **Start Conversation**: Ask questions about your documents
4. **View Agent Reasoning**: Toggle to see agent decision-making process
5. **Review Sources**: Check citations and relevance scores

## 📁 Project Structure

```
rag-agent-app/
├── app.py                          # Main Streamlit application
├── agents/                         # Agent implementations
│   ├── orchestrator.py
│   ├── retrieval_agent.py
│   ├── memory_agent.py
│   ├── response_agent.py
│   └── reflection_agent.py
├── tools/                          # LlamaIndex tools
│   ├── query_tools.py
│   ├── memory_tools.py
│   └── utility_tools.py
├── core/                           # Core functionality
│   ├── document_processor.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── reranker.py
│   └── llm_client.py
├── database/                       # Database operations
│   ├── models.py
│   ├── db_manager.py
│   ├── neon_client.py
│   └── schema.sql
├── memory/                         # Memory management
│   ├── conversation_memory.py
│   └── user_memory.py
├── config/                         # Configuration
│   ├── settings.py
│   └── prompts.py
├── utils/                          # Utilities
│   ├── logger.py
│   ├── validators.py
│   └── helpers.py
└── tests/                          # Tests
    ├── test_agents.py
    ├── test_retrieval.py
    └── test_memory.py
```

## 🧪 Testing

### Quick Component Test

Test all implemented components:

```bash
python scripts/test_components.py
```

This tests:
- LLM Client (Gemini API)
- Embeddings (Google Gemini)
- Database (NeonDB operations)
- Document Processor
- Vector Store (FAISS)
- Reranker
- Retrieval Agent

### Database Connection Test

Test your NeonDB connection:

```bash
python scripts/test_db_connection.py
```

### Unit Tests

Run unit tests with pytest:

```bash
pytest tests/ -v
```

With coverage:

```bash
pytest tests/ --cov=. --cov-report=html
```

See [TESTING.md](TESTING.md) for detailed testing guide.

## 📊 Configuration

All configuration is managed through environment variables (see `.env.example`). Key settings:

- **Retrieval**: `TOP_K_RETRIEVAL`, `TOP_K_RERANK`
- **Chunking**: `CHUNK_SIZE`, `CHUNK_OVERLAP`, `CHUNKING_STRATEGY`
- **LLM**: `TEMPERATURE`, `MAX_TOKENS`, `LLM_MODEL`
- **Re-ranking**: `RERANK_TYPE`, `RERANK_MODEL`

## 🚢 Deployment

### Streamlit Cloud

1. Push your code to GitHub
2. Connect your repository to Streamlit Cloud
3. Set environment variables in Streamlit Cloud settings
4. Deploy!

### Local Production

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## 📝 License

[Add your license here]

## 🤝 Contributing

[Add contribution guidelines here]

## 📧 Support

[Add support information here]
