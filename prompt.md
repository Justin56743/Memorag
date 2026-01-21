# Production-Grade Agentic RAG Application with Re-Ranking

Build a production-ready, agentic Retrieval-Augmented Generation (RAG) application where the entire app functions as an intelligent agent system.

## Core Requirements

### 1. Architecture
- **Agentic Design**: The entire application should operate as an autonomous agent that:
  - Analyzes user queries to determine intent
  - Decides whether to retrieve documents, use memory, or respond directly
  - Routes queries to appropriate sub-agents
  - Synthesizes information from multiple sources
  - Self-reflects on response quality

- **Agent Hierarchy**:
  - **Orchestrator Agent**: Main decision-making agent that coordinates all operations
  - **Retrieval Agent**: Handles document search and re-ranking
  - **Memory Agent**: Manages conversation history and user context
  - **Response Agent**: Generates contextual responses using retrieved information
  - **Reflection Agent**: Validates response quality and relevance

### 2. Technology Stack
- **Frontend**: Streamlit (optimized for deployment)
- **LLM**: Google Gemini API
- **Agent Framework**: LlamaIndex (ReAct Agent, Query Engine Agent)
- **Vector Database**: FAISS for vector similarity search
- **Database**: NeonDB (Postgres) for:
  - User management
  - Conversation history
  - Document metadata
  - Agent state persistence
- **Re-Ranking**: Implement re-ranking pipeline using:
  - Cohere Rerank API, or
  - Cross-encoder models (e.g., `cross-encoder/ms-marco-MiniLM-L-12-v2`), or
  - LlamaIndex's built-in re-rankers
- **Embeddings**: Google Gemini Embeddings or `text-embedding-004`

### 3. Key Features

#### Agentic Capabilities
- **Query Understanding**: Classify query type (factual, conversational, multi-hop reasoning)
- **Tool Selection**: Dynamically choose between retrieval, memory lookup, or direct response
- **Multi-Step Reasoning**: Break down complex queries into sub-tasks
- **Self-Correction**: Validate and refine responses based on retrieved context
- **Adaptive Behavior**: Learn from user feedback within session

#### Advanced Retrieval Pipeline
1. **Initial Retrieval**:
   - Semantic search using FAISS (retrieve top-20 to top-50 candidates)
   - Hybrid search option (combine with BM25 keyword search)
   
2. **Re-Ranking Stage**:
   - Apply re-ranker to initial results
   - Score and re-order based on query-document relevance
   - Return top-k (3-5) most relevant documents
   
3. **Context Optimization**:
   - LlamaIndex's `ContextChatEngine` for context-aware responses
   - Sentence window retrieval for better context
   - Metadata filtering and post-processing

#### Document Processing
- Support multiple formats: PDF, DOCX, TXT, MD, CSV
- LlamaIndex document loaders and node parsers
- Configurable chunking strategies:
  - Sentence splitter
  - Semantic splitter
  - Token-based splitter with overlap
- Metadata extraction (title, author, date, sections)
- Document hierarchy preservation

#### Long-Term Memory with NeonDB
- **User Management**:
  - User profiles with unique IDs
  - User preferences and settings
  - Store User preferences to gain user interests.
  - Session management
  
- **Conversation Storage**:
  - Postgres tables for:
    - `users` (id, name, created_at, preferences)
    - `conversations` (id, user_id, title, created_at)
    - `messages` (id, conversation_id, role, content, timestamp, metadata)
    - `documents` (id, user_id, filename, upload_date, faiss_index_id)
    - `user_preferences` (id, user_id (foreign key to users table), preference_key (VARCHAR), preference_value (JSONB), updated_at (TIMESTAMP))
  
- **Memory Integration**:
  - Retrieve conversation history for context
  - Summarize long conversations
  - Use past interactions to personalize responses

#### Search Engine Features
- Multi-document reasoning
- Source attribution with confidence scores
- Query expansion and reformulation
- Follow-up question generation
- Related document suggestions

### 4. LlamaIndex Implementation

#### Core Components
```python
# Agent Setup
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import QueryEngineTool, ToolMetadata
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.core.postprocessor import SentenceTransformerRerank

# Vector Store with FAISS
faiss_index = faiss.IndexFlatL2(dimension)
vector_store = FaissVectorStore(faiss_index=faiss_index)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

# Index with Re-ranker
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context
)

# Query Engine with Re-ranking
reranker = SentenceTransformerRerank(
    model="cross-encoder/ms-marco-MiniLM-L-12-v2",
    top_n=5
)

query_engine = index.as_query_engine(
    similarity_top_k=20,
    node_postprocessors=[reranker]
)

# Agentic Tools
query_tool = QueryEngineTool(
    query_engine=query_engine,
    metadata=ToolMetadata(
        name="document_search",
        description="Search through uploaded documents for relevant information"
    )
)

# ReAct Agent
agent = ReActAgent.from_tools(
    tools=[query_tool, memory_tool, ...],
    llm=gemini_llm,
    verbose=True
)
```

### 5. NeonDB Integration

#### Setup
- Use `psycopg2` or `sqlalchemy` with async support
- Connection pooling for performance
- Environment variables for connection string

#### Schema
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    title VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER REFERENCES conversations(id),
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    sources JSONB
);

CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    filename VARCHAR(500) NOT NULL,
    file_path TEXT,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    faiss_index_path TEXT,
    metadata JSONB
);

CREATE TABLE user_preferences (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    preference_key VARCHAR(100) NOT NULL,
    preference_value JSONB NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, preference_key)
);

CREATE INDEX idx_user_preferences_user_id ON user_preferences(user_id);
CREATE INDEX idx_user_preferences_key ON user_preferences(preference_key);
CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_documents_user ON documents(user_id);
```

### 6. File Structure
```
rag-agent-app/
├── app.py                          # Main Streamlit application
├── agents/
│   ├── orchestrator.py             # Main orchestrator agent
│   ├── retrieval_agent.py          # Handles search + re-ranking
│   ├── memory_agent.py             # Manages conversation context
│   ├── response_agent.py           # Generates responses
│   └── reflection_agent.py         # Validates outputs
├── tools/
│   ├── query_tools.py              # LlamaIndex query tools
│   ├── memory_tools.py             # Memory retrieval tools
│   └── utility_tools.py            # Helper tools
├── core/
│   ├── document_processor.py       # Document ingestion pipeline
│   ├── embeddings.py               # Embedding generation
│   ├── vector_store.py             # FAISS operations
│   ├── reranker.py                 # Re-ranking implementation
│   └── llm_client.py               # Gemini API wrapper
├── database/
│   ├── models.py                   # SQLAlchemy models
│   ├── db_manager.py               # Database operations
│   └── neon_client.py              # NeonDB connection
├── memory/
│   ├── conversation_memory.py      # Conversation management
│   └── user_memory.py              # User profile management
├── config/
│   ├── settings.py                 # App configuration
│   └── prompts.py                  # Agent prompts
├── utils/
│   ├── logger.py                   # Logging setup
│   ├── validators.py               # Input validation
│   └── helpers.py                  # Utility functions
├── tests/
│   ├── test_agents.py
│   ├── test_retrieval.py
│   └── test_memory.py
├── requirements.txt
├── .env.example
├── README.md
└── .streamlit/
    └── config.toml                 # Streamlit configuration
```

### 7. Required Functionality

#### Streamlit Interface

**Sidebar**
- User selection/creation dropdown
- Current conversation selector
- "New Conversation" button
- Document upload section with progress bar
- Settings expander:
  - Retrieval settings (top_k, re-rank threshold)
  - LLM parameters (temperature, max_tokens)
  - Agent verbosity toggle
- View uploaded documents
- Database connection status indicator

**Main Chat Area**
- Welcome message with agent capabilities
- Chat history with:
  - User messages
  - Agent responses with thinking process (expandable)
  - Source citations with relevance scores
  - Retrieved document snippets
- Input box with submit button
- Clear conversation option
- Export chat option

**Agent Reasoning Display**
- Show agent's decision-making process (optional toggle)
- Display which tools were used
- Show retrieval and re-ranking scores
- Indicate confidence levels

#### Agentic Workflow
```python
# Example agent flow
1. User Query → Orchestrator Agent
2. Orchestrator analyzes intent:
   - Is this a greeting? → Direct response
   - Does it need context? → Check Memory Agent
   - Requires new info? → Retrieval Agent
3. Retrieval Agent:
   - Query FAISS for top-20 candidates
   - Apply re-ranker to get top-5
   - Return with relevance scores
4. Response Agent:
   - Synthesize information
   - Generate response with citations
5. Reflection Agent:
   - Validate response quality
   - Check for hallucinations
   - Suggest improvements if needed
6. Store in Memory via NeonDB
```

### 8. Production Considerations

#### Performance
- Connection pooling for NeonDB
- Caching with `@st.cache_resource` for:
  - FAISS index loading
  - LLM client initialization
  - Database connections
- Async operations for DB queries
- Batch processing for document uploads
- Lazy loading for conversation history

#### Configuration
```python
# .env variables
GEMINI_API_KEY=your_api_key
NEON_DATABASE_URL=postgresql://user:pass@host/db
FAISS_INDEX_PATH=./indexes
DOCUMENT_STORAGE_PATH=./documents
RERANK_MODEL=cross-encoder/ms-marco-MiniLM-L-12-v2
CHUNK_SIZE=512
CHUNK_OVERLAP=50
TOP_K_RETRIEVAL=20
TOP_K_RERANK=5
AGENT_VERBOSE=true
```

#### Error Handling & Logging
- Comprehensive error handling for:
  - API rate limits
  - Database connection failures
  - FAISS index corruption
  - Invalid document formats
- Structured logging with levels (INFO, WARNING, ERROR)
- User-friendly error messages in UI
- Automatic retry logic with exponential backoff

#### Security
- Secure API key management
- SQL injection prevention (parameterized queries)
- Input sanitization
- User session isolation
- Rate limiting per user

### 9. Advanced Features

#### Re-Ranking Options
Implement multiple re-ranking strategies:
1. **Cross-Encoder Re-ranking**: Most accurate, slower
2. **Cohere Rerank API**: Fast, cloud-based
3. **LLM-based Re-ranking**: Use Gemini to score relevance
4. **Hybrid**: Combine multiple approaches

#### Agent Enhancements
- **Multi-Agent Debate**: Multiple agents discuss before final answer
- **Chain-of-Thought**: Show reasoning steps
- **Self-Ask**: Agent asks clarifying questions
- **Iterative Refinement**: Agent refines answer based on feedback

#### Memory Enhancements
- **Conversation Summarization**: Summarize long chats
- **Entity Extraction**: Track mentioned entities
- **User Preference Learning**: Adapt to user patterns
- **Contextual Retrieval**: Use conversation context in search

### 10. Deployment for Streamlit

#### Optimization
- Minimize `st.rerun()` calls
- Use `st.session_state` efficiently
- Implement pagination for long conversations
- Lazy load chat history
- Optimize FAISS index size

#### streamlit/config.toml
```toml
[server]
maxUploadSize = 200
enableXsrfProtection = true

[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"
```

### 11. Deliverables
- ✅ Complete working application
- ✅ requirements.txt with pinned versions
- ✅ Comprehensive README.md:
  - Architecture diagram
  - Setup instructions (local + Streamlit Cloud)
  - NeonDB setup guide
  - Environment configuration
  - Usage examples
  - API documentation
- ✅ .env.example with all required variables
- ✅ SQL schema files for NeonDB
- ✅ Sample documents for testing
- ✅ Unit tests for critical components
- ✅ Performance benchmarks
- ✅ Deployment guide for Streamlit Cloud

### 12. Success Metrics
- Agent correctly routes 95%+ of queries
- Re-ranking improves relevance by 30%+ vs baseline
- Response time < 3 seconds for simple queries
- Support for 1000+ documents per user
- Conversation history loads < 1 second
- Zero data leakage between users

### 13. Optional Enhancements
- **Multi-modal Support**: Handle images, tables, charts
- **Query Analytics**: Track popular queries, success rates
- **A/B Testing**: Compare different agent configurations
- **Feedback Loop**: Learn from user ratings
- **Export Options**: PDF, Markdown, JSON
- **Collaboration**: Share conversations between users
- **Advanced Filters**: Date range, document type, metadata
- **Visualization**: Show retrieval process, agent reasoning graph

## Technical Requirements
- Python 3.10+
- Type hints throughout
- Comprehensive docstrings (Google style)
- PEP 8 compliance
- Async/await where beneficial
- Proper exception handling
- Unit test coverage > 70%
- Integration tests for agent workflows

Build this as a production-ready, intelligent agent system that provides an exceptional user experience while maintaining code quality and scalability.