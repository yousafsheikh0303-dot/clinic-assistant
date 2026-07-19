"""
rag_pipeline.py
----------------
Core RAG (Retrieval-Augmented Generation) pipeline for the Healthcare Clinic
Support Assistant.

Responsibilities:
1. Load clinic documents from the docs/ folder.
2. Split documents into chunks.
3. Create embeddings (local, free HuggingFace model -> no API key needed).
4. Store embeddings in a Chroma vector database (persisted to disk).
5. Expose a retriever that returns the most relevant chunks for a question.
"""

import os

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# ---------------------------------------------------------------------------
# Paths / config
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
PERSIST_DIR = os.path.join(BASE_DIR, "chroma_db")

# Local, free embedding model (downloads once, then runs offline).
EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

COLLECTION_NAME = "clinic_docs"


def load_documents(docs_dir: str = DOCS_DIR):
    """Load every .txt file from the docs/ folder."""
    if not os.path.isdir(docs_dir):
        raise FileNotFoundError(f"docs folder not found at: {docs_dir}")

    loader = DirectoryLoader(
        docs_dir,
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()

    if not docs:
        raise ValueError(f"No .txt documents found in {docs_dir}")

    return docs


def split_documents(docs, chunk_size: int = 800, chunk_overlap: int = 120):
    """Split loaded documents into overlapping chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(docs)


def get_embeddings():
    """Return the embedding function used for both indexing and querying."""
    return HuggingFaceEmbeddings(model_name=EMBED_MODEL_NAME)


def build_vectorstore(force_rebuild: bool = False):
    """
    Build (or load an existing) Chroma vector store from the clinic docs.

    If a persisted DB already exists on disk and force_rebuild is False,
    it is reused instead of re-embedding everything from scratch.
    """
    embeddings = get_embeddings()

    if os.path.exists(PERSIST_DIR) and not force_rebuild:
        vectordb = Chroma(
            persist_directory=PERSIST_DIR,
            embedding_function=embeddings,
            collection_name=COLLECTION_NAME,
        )
        if vectordb._collection.count() > 0:
            return vectordb
        # Persisted dir existed but was empty -> fall through and rebuild.

    docs = load_documents()
    chunks = split_documents(docs)

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=PERSIST_DIR,
        collection_name=COLLECTION_NAME,
    )
    return vectordb


def get_retriever(k: int = 4, force_rebuild: bool = False):
    """Return a retriever object that fetches the top-k relevant chunks."""
    vectordb = build_vectorstore(force_rebuild=force_rebuild)
    return vectordb.as_retriever(search_type="similarity", search_kwargs={"k": k})


if __name__ == "__main__":
    # Quick manual test:  python rag_pipeline.py
    retriever = get_retriever(force_rebuild=True)
    results = retriever.invoke("What are the clinic timings on Friday?")
    for i, r in enumerate(results, 1):
        print(f"\n--- Chunk {i} (source: {r.metadata.get('source')}) ---")
        print(r.page_content[:300])
