
import json
from pathlib import Path
from langchain_core.documents import Document


# ==========================================
# FILE PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "scheme_detail.json"


# ==========================================
# CLEAN SCHEME CONTENT
# ==========================================

def clean_scheme_text(raw_text):

    # Start from the actual scheme information
    start_marker = "Concerned Department:"

    # Stop before website footer information
    end_marker = "Content owned and Maintained by:"

    start_index = raw_text.find(start_marker)

    if start_index != -1:
        raw_text = raw_text[start_index:]

    end_index = raw_text.find(end_marker)

    if end_index != -1:
        raw_text = raw_text[:end_index]

    return raw_text.strip()


# ==========================================
# LOAD SCHEME DATA
# ==========================================

def load_scheme_document():

    print("Loading scheme data...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Scheme data file not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        scheme_data = json.load(file)

    raw_text = scheme_data.get("scheme_details", "")

    cleaned_text = clean_scheme_text(raw_text)

    if not cleaned_text:
        raise ValueError("No scheme details found in the JSON file.")

    # Create LangChain Document
    document = Document(
        page_content=cleaned_text,
        metadata={
            "source": scheme_data.get("source_url", "Unknown"),
            "scheme_name": scheme_data.get(
                "scheme_name",
                "Training to Farmers"
            ),
            "department": "Agriculture - Farmers Welfare Department"
        }
    )

    print("Document loaded successfully!")
    print("Text cleaning completed.")

    return document


# ==========================================
# MAIN FUNCTION
# ==========================================

if __name__ == "__main__":

    document = load_scheme_document()

    print("\n========== CLEAN DOCUMENT CONTENT ==========")
    print(document.page_content)

    print("\n========== DOCUMENT METADATA ==========")
    print(document.metadata)
