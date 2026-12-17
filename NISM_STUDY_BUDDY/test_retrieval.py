
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent
VECTOR_STORE_DIR = PROJECT_DIR / "vector_store"

# Load API key
load_dotenv(PROJECT_DIR / ".env")


# Connect to existing ChromaDB
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vector_db = Chroma(
    collection_name="nism_study_buddy",
    embedding_function=embeddings,
    persist_directory=str(VECTOR_STORE_DIR)
)


# Ask a test question
question = "What is the role of a depository in the securities market?"

print("\n===== RETRIEVAL TEST =====")
print("Question:", question)

# Retrieve top 3 relevant chunks
results = vector_db.similarity_search(
    question,
    k=3
)

for index, doc in enumerate(results, start=1):

    print(f"\nResult {index}")
    print("Source:", doc.metadata.get("source_name"))
    print("Page:", doc.metadata.get("page_number"))
    print("Content:")
    print(doc.page_content[:500])
    print("-" * 50)
