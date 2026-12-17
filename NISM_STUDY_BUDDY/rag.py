
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent
VECTOR_STORE_DIR = PROJECT_DIR / "vector_store"

load_dotenv(PROJECT_DIR / ".env")

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")

if not VECTOR_STORE_DIR.exists():
    raise FileNotFoundError("ChromaDB folder not found. Run ingest.py first.")


# ==========================================
# 2. CONNECT TO CHROMADB
# ==========================================

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vector_db = Chroma(
    collection_name="nism_study_buddy",
    embedding_function=embeddings,
    persist_directory=str(VECTOR_STORE_DIR)
)


# ==========================================
# 3. INITIALIZE GPT-4O MINI
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# ==========================================
# 4. CREATE THE PROMPT
# ==========================================

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are NISM Study Buddy, an educational assistant
for NISM certification preparation.

ANSWER STYLE:
- Give detailed, exam-focused explanations.
- Start with a clear definition or direct answer.
- Explain technical terms in simple English.
- Preserve important NISM terminology.
- Use numbered points for important concepts.
- Include examples only when supported by the context.
- Highlight important exam points.

SOURCE RULES:
- Use ONLY the supplied NISM document context.
- Never invent facts, rules or definitions.
- Do not use outside knowledge to fill missing information.
- If the context does not support the answer,
  clearly say so.
- Do not present old document content as current
  regulatory guidance without verification.

REFERENCES:
- Cite important factual claims using the exact PDF filename
  and page number.
- Example: (NISM_Mutual_Funds.pdf, Page 38).
- Never use labels such as Source 1 or Source 2.
- Never invent a filename or page number.
- Cite only documents that support the claim.

Keep the answer clear, structured and useful
for NISM examination preparation.
"""
    ),
    (
        "human",
        """
QUESTION:
{question}

RETRIEVED NISM DOCUMENT CONTEXT:
{context}

Prepare the answer using the instructions above.
"""
    )
])


# ==========================================
# 5. AUTOMATIC DOCUMENT IDENTIFICATION
# ==========================================

def retrieve_documents(question, k=4):

    # Search across all three PDFs
    initial_results = vector_db.similarity_search_with_score(
        question,
        k=12
    )

    if not initial_results:
        return []

    # Count matching chunks for each PDF
    document_scores = {}

    for doc, score in initial_results:

        source = doc.metadata.get("source_name")

        if not source:
            continue

        if source not in document_scores:
            document_scores[source] = {
                "count": 0,
                "best_score": float("inf")
            }

        document_scores[source]["count"] += 1

        document_scores[source]["best_score"] = min(
            document_scores[source]["best_score"],
            score
        )

    if not document_scores:
        return []

    # Select the most relevant PDF
    selected_source = min(
        document_scores,
        key=lambda source: (
            -document_scores[source]["count"],
            document_scores[source]["best_score"]
        )
    )

    print(f"\nSelected document: {selected_source}")

    # Retrieve chunks only from selected PDF
    results = vector_db.similarity_search(
        question,
        k=k,
        filter={"source_name": selected_source}
    )

    return results


# ==========================================
# 6. FORMAT RETRIEVED DOCUMENTS
# ==========================================

def format_context(documents):

    context_parts = []

    for index, doc in enumerate(documents, start=1):

        source = doc.metadata.get(
            "source_name", "Unknown source"
        )

        page = doc.metadata.get(
            "page_number", "Unknown page"
        )

        content = doc.page_content

        context_parts.append(
            f"""
DOCUMENT {index}
PDF filename: {source}
Page number: {page}

Content:
{content}
"""
        )

    return "\n".join(context_parts)


# ==========================================
# 7. GENERATE THE ANSWER
# ==========================================

def ask_nism_buddy(question):

    if not question.strip():
        return "Please enter a question."

    print("\nSearching NISM documents...")

    documents = retrieve_documents(question)

    if not documents:
        return (
            "I could not find relevant information "
            "in the uploaded NISM documents."
        )

    context = format_context(documents)

    print("Generating answer...\n")

    response = (prompt | llm).invoke({
        "question": question,
        "context": context
    })

    return response.content


# ==========================================
# 8. RUN THE CHAT APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n================================")
    print("       NISM STUDY BUDDY")
    print("================================")

    print("Ask questions from your NISM PDFs.")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("You: ")

        if question.lower().strip() == "exit":
            print("\nThank you for using NISM Study Buddy!")
            break

        try:
            answer = ask_nism_buddy(question)

            print("\nNISM Study Buddy:")
            print(answer)
            print("\n" + "=" * 60)

        except Exception as error:
            print("\nAn error occurred:")
            print(error)
            print("\nPlease check the error before continuing.")

