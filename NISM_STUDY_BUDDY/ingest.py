
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


# PROJECT PATHS
PROJECT_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = PROJECT_DIR / "documents"
VECTOR_STORE_DIR = PROJECT_DIR / "vector_store"

# Load environment variables
load_dotenv(PROJECT_DIR / ".env")


def load_and_chunk_pdfs():

    print("\n===== NISM STUDY BUDDY =====")
    print("Starting PDF processing...\n")

    pdf_files = sorted(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF files found in documents folder.")

    all_pages = []

    # STEP 1: Extract PDF text
    for pdf_file in pdf_files:

        print(f"Reading: {pdf_file.name}")

        loader = PyPDFLoader(str(pdf_file))
        pages = loader.load()

        for page in pages:

            page_number = page.metadata.get("page", 0) + 1

            page.metadata["source_name"] = pdf_file.name
            page.metadata["page_number"] = page_number

            text = page.page_content.strip()
            lines = text.splitlines()

            # Remove a standalone numeric first line
            if lines and lines[0].strip().isdigit():
                lines = lines[1:]

            text = "\n".join(lines).strip()
            page.page_content = text

            if text:
                all_pages.append(page)

        print(f"Pages in PDF: {len(pages)}")

    # STEP 2: Split text into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = text_splitter.split_documents(all_pages)

    print("\n===== EXTRACTION REPORT =====")
    print(f"PDF files processed: {len(pdf_files)}")
    print(f"Pages with text: {len(all_pages)}")
    print(f"Total chunks created: {len(chunks)}")

    return chunks


def create_vector_database(chunks):

    print("\n===== CHROMADB SETUP =====")

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_actual_openai_api_key":
        raise ValueError(
            "OPENAI_API_KEY is missing. Check your .env file."
        )

    if not chunks:
        raise ValueError("No chunks available to store.")

    # STEP 3: Create embeddings
    print("Creating OpenAI embeddings...")

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    # STEP 4: Remove an old database before rebuilding
    if VECTOR_STORE_DIR.exists():
        shutil.rmtree(VECTOR_STORE_DIR)

    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)

    # STEP 5: Store chunks in ChromaDB
    print("Storing documents in ChromaDB...")

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="nism_study_buddy",
        persist_directory=str(VECTOR_STORE_DIR)
    )

    print("\n===== VECTOR DATABASE REPORT =====")
    print("Database created successfully!")
    print(f"Stored chunks: {vector_db._collection.count()}")
    print(f"Database location: {VECTOR_STORE_DIR}")

    return vector_db


if __name__ == "__main__":

    chunks = load_and_chunk_pdfs()

    vector_db = create_vector_database(chunks)

    print("\nNISM Study Buddy database is ready!")
