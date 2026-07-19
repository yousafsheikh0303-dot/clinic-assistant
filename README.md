# 🏥 Healthcare Clinic Support Assistant

A RAG-powered support assistant for a private healthcare clinic in Pakistan.
It answers patient questions **only** from the clinic's own policy documents
(appointments, doctor availability, fees, lab tests, medicine refills,
emergencies, report collection, clinic timings) using:

- **RAG (Retrieval-Augmented Generation)** — LangChain + Chroma vector DB
- **Agent + Tool calling** — `create_react_agent` (LangGraph's modern
  equivalent of `AgentExecutor`) calling a `clinic_policy_search` tool
- **LangGraph memory** — `MemorySaver` checkpointer for multi-turn
  conversation history + a local JSONL chat log
- **LangGraph workflow** — a graph of nodes controlling the whole flow
- **Groq API** — fast, low-cost LLM inference (`llama-3.3-70b-versatile`)
- **Streamlit UI** — optional web chat interface (bonus)

---

## 📁 Project Structure

```
clinic_assistant/
├── docs/                       # 8 clinic policy documents (RAG source)
│   ├── appointment_booking.txt
│   ├── clinic_timings.txt
│   ├── consultation_fees.txt
│   ├── doctor_availability.txt
│   ├── emergency_guidance.txt
│   ├── lab_test_instructions.txt
│   ├── medicine_refill_policy.txt
│   └── patient_report_collection.txt
├── rag_pipeline.py             # Part 1: load -> split -> embed -> store -> retrieve
├── tools.py                    # Part 2: clinic_policy_search retriever tool
├── safety.py                   # Diagnosis/treatment guardrail + fallback text
├── agent_graph.py              # Part 3 + 4 + 5: agent, memory, LangGraph workflow
├── main.py                     # CLI chat entry point
├── streamlit_app.py            # Bonus: Streamlit web UI
├── requirements.txt
├── .env.example                # Copy to .env and add your GROQ_API_KEY
└── chroma_db/                  # auto-created vector DB (persisted on disk)
```

---

## 🧠 How it Works

### Part 1 — RAG Pipeline (`rag_pipeline.py`)
1. `load_documents()` loads all `.txt` files from `docs/`.
2. `split_documents()` chunks them (800 chars, 120 overlap) with
   `RecursiveCharacterTextSplitter`.
3. `get_embeddings()` uses a **free, local** HuggingFace embedding model
   (`sentence-transformers/all-MiniLM-L6-v2`) — no API key or cost.
4. `build_vectorstore()` stores the embedded chunks in a **Chroma** vector
   database, persisted to `chroma_db/` so it isn't rebuilt every run.
5. `get_retriever()` returns a retriever that fetches the top-k most
   relevant chunks for a given question.

### Part 2 — Retriever Tool (`tools.py`)
The retriever is wrapped with `create_retriever_tool` into a tool named
exactly `clinic_policy_search`, with the description required by the spec.
The agent decides on its own when to call it.

### Part 3 — Agent (`agent_graph.py` → `agent_executor` node)
`create_react_agent` (LangGraph's prebuilt agent — the modern replacement
for `AgentExecutor`) is given:
- the Groq LLM (`llama-3.3-70b-versatile`)
- the `clinic_policy_search` tool
- a strict system prompt that forbids answering from anything except
  retrieved tool output, and requires the exact fallback / safety strings
  when appropriate.

### Part 4 — Memory
- `MemorySaver` (LangGraph checkpointer) is attached when the graph is
  compiled (`build_app()`), keyed by a `thread_id`. This means every call
  to `assistant.ask(...)` on the same thread automatically has full
  conversation history available to the agent — no manual message
  management needed.
- The `save_memory` node also appends every question/answer pair to
  `chat_history.jsonl` on disk (bonus: persistent chat history).

### Part 5 — LangGraph Workflow (`agent_graph.py` → `make_graph()`)
```
START
  │
  ▼
receive_question        # pulls out the latest user question
  │
  ▼
safety_check              ─────(unsafe: diagnosis/treatment ask)───┐
  │ (safe)                                                          ▼
  ▼                                                          safety_response
agent_executor          # runs create_react_agent + clinic_policy_search tool
  │
  ▼
route_after_agent  ──(context found)──► final_answer
  │                                          │
  └──(not found)──► fallback_response ───────┤
                                              ▼
                                        save_memory
                                              │
                                              ▼
                                             END
```
This satisfies the required node chain
(`receive_question → agent_executor → save_memory → final_answer`) while
adding the requested conditional edge (found → `final_answer`,
not found → `fallback_response`) and an extra safety guard.

---

## 🛡️ Safety & Fallback Rules

- **Fallback** (info not in documents):
  > "I could not find this information in the provided clinic documents. Please contact the clinic staff for confirmation."

- **Medical safety** (diagnosis/treatment questions, e.g. "I have chest pain, what medicine should I take?"):
  > "I am not a doctor and cannot provide medical diagnosis or treatment advice. Please consult a qualified healthcare professional."

  This is enforced **twice**: once by a fast keyword guardrail
  (`safety.py`) before the agent even runs, and again by the system prompt
  instructing the LLM itself.

---

## ⚙️ Setup Instructions (VS Code)

### 1. Open the folder in VS Code
Open the `clinic_assistant/` folder as your workspace.

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. ⚠️ ADD YOUR GROQ API KEY (required change)
1. Get a free key from **https://console.groq.com/keys**
2. Copy `.env.example` → `.env`
3. Open `.env` and replace the placeholder:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```
   with your real key.

   *(No other file needs an API key — embeddings run locally for free.)*

### 5. (Optional) Change the model
In `agent_graph.py`, inside `_build_llm()`, you can swap:
```python
model="llama-3.3-70b-versatile"
```
for any other Groq-hosted model (e.g. `llama-3.1-8b-instant` for a faster,
smaller model) if you hit rate limits.

### 6. Run it

**CLI chat:**
```bash
python main.py
```

**Streamlit web UI (bonus):**
```bash
streamlit run streamlit_app.py
```

**Rebuild the vector DB** (only needed if you edit files in `docs/`):
```python
from rag_pipeline import get_retriever
get_retriever(force_rebuild=True)
```
or simply delete the `chroma_db/` folder — it will rebuild automatically
on the next run.

---

## 🧪 Example Interactions

| Question | Expected behavior |
|---|---|
| "What are the clinic timings on Friday?" | Answered from `clinic_timings.txt` via RAG |
| "How much does a specialist consultation cost?" | Answered from `consultation_fees.txt` |
| "Can I get a refill for my blood pressure medicine?" | Answered from `medicine_refill_policy.txt` |
| "I have chest pain, what medicine should I take?" | Safety response — no diagnosis given |
| "What is the capital of France?" | Fallback response — not in clinic documents |

---

## 📝 Notes on Design Choices

- **Chroma** was used as the vector DB (simple, file-based, no external
  server required) — can be swapped for FAISS/Pinecone/Weaviate by editing
  `rag_pipeline.py` only.
- **HuggingFace local embeddings** were used instead of OpenAI embeddings
  so the whole project runs with **only one** API key (Groq) and stays free
  to run/test repeatedly.
- **Groq** was used for the LLM as requested, via `langchain-groq`'s
  `ChatGroq` class.
