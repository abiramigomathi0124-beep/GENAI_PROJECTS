
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

ENTITY_FILE = BASE_DIR / "data" / "extracted_entities.json"
RELATIONSHIP_FILE = BASE_DIR / "data" / "extracted_relationships.json"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_driver():

    if not all([NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD]):
        raise ValueError("Neo4j credentials are missing. Check .env.")

    return GraphDatabase.driver(
        NEO4J_URI,
        auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
    )


# ==========================================
# LOAD JSON DATA
# ==========================================

def load_json_data(file_path):

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# STORE ENTITIES AS NODES
# ==========================================

def create_entity_node(tx, entity):

    query = """
    MERGE (e:Entity {name: $name})
    SET e.type = $type,
        e.details = $details
    """

    tx.run(
        query,
        name=entity["name"],
        type=entity["type"],
        details=entity["details"]
    )


# ==========================================
# STORE RELATIONSHIPS
# ==========================================


def create_relationship(tx, relationship):

    query = """
    MATCH (source:Entity {name: $source_entity})
    MATCH (target:Entity {name: $target_entity})
    CALL {
        WITH source, target
        CREATE (source)-[r:RELATED_TO {
            type: $relationship,
            details: $details
        }]->(target)
        RETURN r
    }
    RETURN r
    """

    tx.run(
        query,
        source_entity=relationship["source_entity"],
        target_entity=relationship["target_entity"],
        relationship=relationship["relationship"],
        details=relationship["details"]
    )


# ==========================================
# STORE GRAPH DATA
# ==========================================

def store_graph_data():

    entities = load_json_data(ENTITY_FILE)
    relationships = load_json_data(RELATIONSHIP_FILE)

    driver = get_driver()

    try:
        with driver.session(database=NEO4J_DATABASE) as session:

            print("\nStoring entities...")

            for entity in entities:
                session.execute_write(create_entity_node, entity)

            print("Entities stored:", len(entities))

            print("\nStoring relationships...")

            for relationship in relationships:
                session.execute_write(create_relationship, relationship)

            print("Relationships processed:", len(relationships))

        print("\nGraph storage completed successfully!")

    finally:
        driver.close()


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":
    store_graph_data()
