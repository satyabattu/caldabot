# 🤖 CaldaBot — Smart Business Operations FAQ Chatbot

> A RAG-based intelligent chatbot for startup and business operations queries, built using Claude (Anthropic), FAISS, and Sentence Transformers.

---

## Overview

CaldaBot is a **Retrieval-Augmented Generation (RAG)** system that answers questions about startup operations, hiring, funding, workflows, taxes, and more.

Instead of relying solely on a language model's training data, CaldaBot:
1. **Retrieves** the most semantically relevant FAQ entries from a FAISS vector store
2. **Augments** the prompt with that context
3. **Generates** a grounded, accurate response using Claude (Anthropic)

This ensures answers are factual, context-aware, and domain-specific.

---

## Architecture

```
User Query
    │
    ▼
Sentence Transformer (all-MiniLM-L6-v2)
    │  embeds query
    ▼
FAISS Vector Index
    │  top-k similarity search
    ▼
Retrieved FAQ Chunks
    │  injected as context
    ▼
Claude API (claude-sonnet-4-20250514)
    │  generates grounded response
    ▼
Streamlit UI → User
```

---

## Tech Stack

| Component | Tool |
|-----------|------|
| LLM | Claude claude-sonnet-4-20250514 (Anthropic) |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers) |
| Vector Store | FAISS (faiss-cpu) |
| UI | Streamlit |
| Language | Python 3.10+ |

---

## Project Structure

```
caldabot/
├── app.py              # Streamlit chat UI
├── ingest.py           # Embedding + FAISS index builder
├── rag_pipeline.py     # Retrieval + Claude generation logic
├── data/
│   ├── faq.json        # Structured FAQ knowledge base (20 entries)
│   ├── faiss_index.bin # Generated FAISS index (after ingestion)
│   └── chunks.pkl      # Serialized text chunks (after ingestion)
├── requirements.txt
└── README.md
```

---

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/satyabattu/caldabot.git
cd caldabot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key
```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

### 4. Run ingestion (build the FAISS index)
```bash
python ingest.py
```

### 5. Launch the app
```bash
streamlit run app.py
```

---

## Knowledge Base

The FAQ dataset (`data/faq.json`) covers **20 curated business operations topics**:

- Startup registration (India)
- Private Limited Company vs LLP
- Hiring your first employee
- Tax obligations for startups
- Business workflow design
- Project management tools
- Remote team building
- SOPs (Standard Operating Procedures)
- Cash flow management
- Startup funding options
- Pitch deck structure
- Business plan writing
- Payroll setup
- Product-market fit
- Intellectual property protection
- Business task automation
- Employee onboarding
- KPI setting
- Customer complaint handling
- B2B vs B2C business models
- Marketing strategy

---

## How RAG Works in CaldaBot

1. **Ingestion** (`ingest.py`): Each FAQ entry (question + answer) is embedded using `all-MiniLM-L6-v2` and stored in a FAISS flat L2 index.

2. **Retrieval** (`rag_pipeline.py`): On user query, the same embedding model encodes the query, and FAISS returns the top-3 most similar chunks by L2 distance.

3. **Fallback Handling**: If the nearest chunk has a distance above the threshold (1.5), CaldaBot returns a graceful fallback message instead of hallucinating.

4. **Generation** (`rag_pipeline.py`): The retrieved chunks are injected into Claude's context window with a system prompt defining CaldaBot's persona. Claude generates a grounded, concise answer.

---

## Sample Questions to Try

- *How do I register a startup in India?*
- *What is the difference between B2B and B2C?*
- *How do I automate repetitive business tasks?*
- *How do I get funding for my startup?*
- *What is product-market fit and how do I know if I have it?*

---

## Built By

**Satya Pushyami Battu**
BEng Computer Science (First Class Honours), Anglia Ruskin University  
MSc AI candidate, King's College London (Sept 2026)  
[GitHub](https://github.com/satyabattu) · [LinkedIn](https://linkedin.com/in/satyeabattu)

---

*Built as part of the Calder AI/ML Internship project assessment.*
