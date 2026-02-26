# backend/create_kb.py
from knowledge_base import create_vector_store

if __name__ == "__main__":
    print("Starting the knowledge base creation process...")
    create_vector_store()
    print("Process finished.")