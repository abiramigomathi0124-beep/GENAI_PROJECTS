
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

ENTITY_FILE = BASE_DIR / "data" / "extracted_entities.json"
OUTPUT_FILE = BASE_DIR / "data" / "extracted_relationships.json"


# ==========================================
# RELATIONSHIP OUTPUT STRUCTURE
# ==========================================

class Relationship(BaseModel):
    source_entity: str = Field(
        description="Exact name of the starting entity"
    )

    relationship: str = Field(
        description="Relationship between the two entities"
    )

    target_entity: str = Field(
        description="Exact name of the connected entity"
    )

    details: str = Field(
        description="Short explanation supported by the source document"
    )


class SchemeRelationships(BaseModel):
    relationships: list[Relationship] = Field(
        description="List of relationships found in the scheme document"
    )


# ==========================================
# OPENAI MODEL
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

structured_llm = llm.with_structured_output(
    SchemeRelationships,
    method="function_calling"
)


# ==========================================
# RELATIONSHIP MAPPING
# ==========================================

def map_relationships():

    print("Loading scheme document...")

    document = load_scheme_document()

    print("\nLoading extracted entities...")

    if not ENTITY_FILE.exists():
        raise FileNotFoundError(
            "Entity file not found. Run entity_extraction.py first."
        )

    with open(ENTITY_FILE, "r", encoding="utf-8") as file:
        entities = json.load(file)

    if not entities:
        raise ValueError("No entities found in the JSON file.")

    entity_names = {
        entity["name"]
        for entity in entities
    }

    print("Entities loaded:", len(entities))

    print("\nSending data to OpenAI for relationship mapping...")

    prompt = f"""
    You are a knowledge graph relationship extraction assistant.

    Your task is to identify relationships between entities
    using the government scheme document.

    EXTRACTED ENTITIES:
    {json.dumps(entities, ensure_ascii=False, indent=4)}

    ORIGINAL DOCUMENT:
    {document.page_content}

    RULES:

    1. Use only entities from the extracted entity list.
    2. Use the exact entity names provided.
    3. Do not create new entities.
    4. Extract only relationships supported by the document.
    5. Do not invent relationships.
    6. Keep relationship names short and use UPPERCASE.
    7. Include a short explanation for every relationship.
    8. Do not create relationships for blank or unspecified fields.

    IMPORTANT SOURCE DETAILS:

    - The Agriculture - Farmers Welfare Department is concerned
      with the Training to Farmers scheme.
    - Farmers are the beneficiaries.
    - The scheme description refers to maize-growing farmers.
    - The scheme is applicable in the districts listed in the document.
    - The funding pattern is Rs.300 per farmer for 2 days.
    - Small and marginal farmers receive preference.
    - 24% flow to SC/ST farmers will be ensured.
    - 20% flow to women farmers and women groups.
    - Applications are submitted through the listed agricultural
      officers at village, block and district levels.

    IMPORTANT:

    Do not say that only small and marginal farmers are eligible.
    The document says all maize-growing farmers are eligible.
    Preference for small and marginal farmers is separate.

    Do not treat the 24% and 20% allocation statements as
    general eligibility requirements.

    Return the relationships in the required structured format.
    """

    result = structured_llm.invoke(prompt)

    # ==========================================
    # VALIDATE RELATIONSHIPS
    # ==========================================

    valid_relationships = []
    rejected_relationships = []

    for item in result.relationships:

        relationship_data = item.model_dump()

        source = relationship_data["source_entity"]
        target = relationship_data["target_entity"]

        if source not in entity_names or target not in entity_names:
            rejected_relationships.append(relationship_data)
            continue

        valid_relationships.append(relationship_data)

    # ==========================================
    # SAVE OUTPUT
    # ==========================================

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            valid_relationships,
            file,
            ensure_ascii=False,
            indent=4
        )

    # ==========================================
    # DISPLAY RESULTS
    # ==========================================

    print("\nRelationship mapping completed!")

    print("\n========== EXTRACTED RELATIONSHIPS ==========")

    print(
        json.dumps(
            valid_relationships,
            ensure_ascii=False,
            indent=4
        )
    )

    print("\nTotal valid relationships:", len(valid_relationships))
    print("Rejected relationships:", len(rejected_relationships))

    print("\nSaved to:", OUTPUT_FILE)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":
    map_relationships()
