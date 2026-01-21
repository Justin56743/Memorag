# Quick Test Guide

## 🚀 Fast Testing (3 Steps)

### Step 1: Setup Environment

Make sure you have a `.env` file with:

```env
GEMINI_API_KEY=your_gemini_api_key_here
NEON_DATABASE_URL=postgresql://user:pass@host/dbname?sslmode=require
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: First run will download the reranker model (~50MB) - this is normal!

### Step 3: Run Tests

```bash
python scripts/test_components.py
```

## ✅ What Gets Tested

1. **LLM Client** - Tests Gemini API connection and completion
2. **Embeddings** - Tests embedding generation (query + batch)
3. **Database** - Tests NeonDB connection and CRUD operations
4. **Document Processor** - Tests file loading and chunking
5. **Vector Store** - Tests FAISS indexing and search
6. **Reranker** - Tests cross-encoder re-ranking
7. **Retrieval Agent** - Tests end-to-end document retrieval

## 📊 Expected Output

You should see output like:

```
============================================================
RAG System Component Tests
============================================================

============================================================
Testing LLM Client
============================================================
✓ LLM Client initialized
✓ Completion test: Hello, World! This is a test...

============================================================
Testing Embeddings
============================================================
✓ Embedding Generator initialized
✓ Query embedding generated: dimension=768
✓ Batch embeddings generated: 3 embeddings
✓ Embedding dimension: 768

[... more tests ...]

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

## ⚠️ Troubleshooting

### "GEMINI_API_KEY must be provided"
- Add your Gemini API key to `.env` file

### "NEON_DATABASE_URL must be provided"
- Add your NeonDB connection string to `.env`
- Test connection first: `python scripts/test_db_connection.py`

### Import Errors
- Run: `pip install -r requirements.txt`
- Make sure you're in the project directory

### Reranker Download
- First run downloads the model (~50MB)
- This is normal and only happens once
- Requires internet connection

## 🎯 Next Steps

After all tests pass:
1. ✅ System is ready for development
2. ✅ Continue implementing remaining agents
3. ✅ Build Streamlit UI

See [TESTING.md](TESTING.md) for detailed testing guide.
