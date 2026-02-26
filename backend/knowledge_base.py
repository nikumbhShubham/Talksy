# backend/knowledge_base.py
import os
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

from config import KNOWLEDGE_BASE_PATH, VECTOR_STORE_PATH

# Use a standard, high-quality open-source model for creating embeddings
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def create_vector_store():
    """
    Loads documents, splits them, creates embeddings, and saves them to a FAISS vector store.
    This function only needs to be run once, or whenever the knowledge base data changes.
    """
    if os.path.exists(VECTOR_STORE_PATH):
        print(f"Vector store already exists at {VECTOR_STORE_PATH}. Skipping creation.")
        return

    print(f"Loading documents from {KNOWLEDGE_BASE_PATH}...")
    loader = TextLoader(KNOWLEDGE_BASE_PATH)
    documents = loader.load()

    print("Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=150)
    docs = text_splitter.split_documents(documents)

    print(f"Creating embeddings using '{EMBEDDING_MODEL_NAME}'...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

    print("Creating FAISS vector store and saving to disk...")
    db = FAISS.from_documents(docs, embeddings)
    db.save_local(VECTOR_STORE_PATH)
    print("Vector store created successfully.")

class KnowledgeBase:
    """Handles loading and querying the vector store."""
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        self.db = None
        self.retriever = None
        self._load()

    def _load(self):
        """Load the vector store from disk if it exists."""
        if not os.path.exists(VECTOR_STORE_PATH):
            print("WARNING: Vector store not found. Run `create_kb.py` or upload KB via API.")
            return
        self.db = FAISS.load_local(VECTOR_STORE_PATH, self.embeddings, allow_dangerous_deserialization=True)
        self.retriever = self.db.as_retriever(search_kwargs={"k": 5})
        print("Knowledge base loaded successfully.")

    def rebuild(self, file_path: str):
        """
        Rebuild the vector store from a new source file.
        This allows changing the knowledge base at runtime.
        """
        print(f"Rebuilding knowledge base from {file_path}...")
        loader = TextLoader(file_path)
        documents = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=150)
        docs = text_splitter.split_documents(documents)
        self.db = FAISS.from_documents(docs, self.embeddings)
        self.db.save_local(VECTOR_STORE_PATH)
        self.retriever = self.db.as_retriever(search_kwargs={"k": 5})
        print("Knowledge base rebuilt successfully.")

    def search(self, query: str) -> str:
        """
        Searches the vector store for relevant documents and returns them as a single string.
        Returns a message if the knowledge base is not loaded.
        """
        if self.retriever is None:
            return "No knowledge base loaded. Please upload a knowledge base file."
        print(f"Searching knowledge base for: '{query}'")
        docs = self.retriever.invoke(query)
        if not docs:
            return "No relevant information found in the knowledge base."
        return "\n\n".join([doc.page_content for doc in docs])