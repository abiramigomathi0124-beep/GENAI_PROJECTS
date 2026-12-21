
import json
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

from document_loader import load_scheme_document


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

OUTPUT_FILE = BASE_DIR / "data" / "extracted_entities.json"


# ==========================================
# ENTITY OUTPUT STRUCTURE
# ==========================================

class Entity(BaseModel):
    name: str = Field(
        description="Name of the entity found in the document"
    )

    type: str = Field(
        description="Category of the entity"
    )

    details: str = Field(
        description="Short details about the entity"
    )


class SchemeEntities(BaseModel):
    entities: list[Entity] = Field(
        description="List of entities extracted from the document"
    )


# ==========================================
# OPENAI MODEL
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

structured_llm = llm.with_structured_output(
    SchemeEntities,
    method="function_calling"
)


# ==========================================
# ENTITY EXTRACTION
# ==========================================

def extract_entities():

    print("Loading scheme document...")

    document = load_scheme_document()

    print("Sending document to OpenAI...")

    prompt = f"""
    Extract entities from the following Tamil Nadu government scheme document.

    Identify entities such as:
    - Government
    - Department
    - Scheme
    - Beneficiary
    - Crop
    - District
    - Benefit
    - Funding
    - Eligibility
    - Farmer Category
    - Government Officer

    Rules:
    1. Extract only information present in the document.
    2. Do not invent missing information.
    3. Keep each entity separate.
    4. Include a short detail for each entity.
    5. Use the correct entity type.
    6. Do not treat blank fields as confirmed information.
    7. Preserve the difference between eligibility and preference.

    DOCUMENT:
    {document.page_content}
    """

    result = structured_llm.invoke(prompt)

    entities = [
        entity.model_dump()
        for entity in result.entities
    ]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            entities,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nEntity extraction completed!")

    print("\n========== EXTRACTED ENTITIES ==========")

    print(
        json.dumps(
            entities,
            ensure_ascii=False,
            indent=4
        )
    )

    print("\nSaved to:", OUTPUT_FILE)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":
    extract_entities()
