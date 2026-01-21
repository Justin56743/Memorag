# Testing Guide

This guide explains how to test the RAG system components.

## Prerequisites

1. **Environment Setup**
   - Create a `.env` file with:
     ```env
     GEMINI_API_KEY=your_gemini_api_key
     NEON_DATABASE_URL=postgresql://user:pass@host/dbname?sslmode=require
     ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize Database**
   ```bash
   python scripts/test_db_connection.py
   ```

## Running Tests

### Quick Test (All Components)

Run the comprehensive test script:

```bash
python scripts/test_components.py
```

This will test:
- ✅ LLM Client (Gemini API)
- ✅ Embeddings (Google Gemini)
- ✅ Database (NeonDB operations)
- ✅ Document Processor (file loading & chunking)
- ✅ Vector Store (FAISS indexing)
- ✅ Reranker (cross-encoder)
- ✅ Retrieval Agent (end-to-end retrieval)

### Individual Component Tests

#### Test Database Connection Only

```bash
python scripts/test_db_connection.py
```

#### Test LLM Client

```python
from core.llm_client import LLMClient
import os
from dotenv import load_dotenv

load_dotenv()
client = LLMClient(api_key=os.getenv("GEMINI_API_KEY"))
response = client.complete("Hello!")
print(response)
```

#### Test Embeddings

```python
from core.embeddings import EmbeddingGenerator
import os
from dotenv import load_dotenv

load_dotenv()
generator = EmbeddingGenerator(api_key=os.getenv("GEMINI_API_KEY"))
embedding = generator.generate_query_embedding("test query")
print(f"Dimension: {len(embedding)}")
```

#### Test Document Processing

```python
from core.document_processor import DocumentProcessor
from pathlib import Path

processor = DocumentProcessor(chunk_size=256, chunk_overlap=25)
documents = processor.load_document(Path("test.txt"), user_id=1)
chunked = processor.chunk_documents(documents)
print(f"Created {len(chunked)} chunks")
```

#### Test Vector Store

```python
from core.vector_store import VectorStoreManager
from core.embeddings import EmbeddingGenerator
from llama_index.core import Document
import os
from dotenv import load_dotenv

load_dotenv()
embedding_gen = EmbeddingGenerator(api_key=os.getenv("GEMINI_API_KEY"))
dimension = embedding_gen.get_embedding_dimension()

vector_store = VectorStoreManager(embedding_dimension=dimension)
docs = [Document(text="Test document")]
index = vector_store.create_index(docs)
query_engine = vector_store.get_query_engine()
response = query_engine.query("test")
print(response)
```

## Expected Output

When running `test_components.py`, you should see:

```
============================================================
RAG System Component Tests
============================================================

============================================================
Testing LLM Client
============================================================
✓ LLM Client initialized
✓ Completion test: Hello, World! This is a test response...

============================================================
Testing Embeddings
============================================================
✓ Embedding Generator initialized
✓ Query embedding generated: dimension=768
✓ Batch embeddings generated: 3 embeddings
✓ Embedding dimension: 768

============================================================
Testing Database
============================================================
✓ NeonClient initialized
✓ Database connection successful
✓ Schema initialized
✓ DatabaseManager initialized
✓ User created: ID=1
✓ User retrieved: test_user_12345
✓ Conversation created: ID=1
✓ Message added: ID=1
✓ Messages retrieved: 1 message(s)

============================================================
Test Summary
============================================================
LLM Client: ✅ PASS
Embeddings: ✅ PASS
Database: ✅ PASS
Document Processor: ✅ PASS
Vector Store: ✅ PASS
Reranker: ✅ PASS
Retrieval Agent: ✅ PASS

Total: 7/7 tests passed

🎉 All tests passed! System is ready.
```

## Troubleshooting

### API Key Errors

**Error**: `GEMINI_API_KEY must be provided`
- **Solution**: Add `GEMINI_API_KEY` to your `.env` file

### Database Connection Errors

**Error**: `NEON_DATABASE_URL must be provided`
- **Solution**: Add your NeonDB connection string to `.env`
- **Check**: Run `python scripts/test_db_connection.py` first

### Reranker Download

**First run**: The reranker will download the model (~50MB)
- This is normal and only happens once
- Make sure you have internet connection

### Import Errors

**Error**: `ModuleNotFoundError`
- **Solution**: Install dependencies: `pip install -r requirements.txt`

### Database Schema Errors

**Error**: `relation already exists`
- **Solution**: This is normal if tables already exist. The test handles this.

## Next Steps

After all tests pass:

1. ✅ Core components are working
2. ✅ Ready to implement remaining agents
3. ✅ Ready to build Streamlit UI

Continue with:
- Memory Agents implementation
- Response Agent implementation
- Reflection Agent implementation
- Orchestrator Agent implementation
- Streamlit UI development
