
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")


def get_driver():
    if not all([NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD]):
        raise ValueError("Neo4j credentials are missing. Check .env.")

    return GraphDatabase.driver(
        NEO4J_URI,
        auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
    )


def get_all_districts(session):
    query = """
    MATCH (s:Entity {name: "Training to Farmers"})
          -[r:RELATED_TO {type: "APPLICABLE_IN"}]->(d:Entity)
    RETURN d.name AS district
    ORDER BY district
    """
    return [record["district"] for record in session.run(query)]


def get_department(session):
    query = """
    MATCH (d:Entity)-[r:RELATED_TO]->(s:Entity {name: "Training to Farmers"})
    WHERE r.type = "CONCERNED_WITH"
    RETURN d.name AS department
    """
    return [record["department"] for record in session.run(query)]


def get_beneficiaries(session):
    query = """
    MATCH (f:Entity)-[r:RELATED_TO]->(s:Entity {name: "Training to Farmers"})
    WHERE r.type = "BENEFICIARY_OF"
    RETURN f.name AS beneficiary
    """
    return [record["beneficiary"] for record in session.run(query)]


def get_funding_pattern(session):
    query = """
    MATCH (s:Entity {name: "Training to Farmers"})
          -[r:RELATED_TO]->(f:Entity)
    WHERE r.type = "FUNDED_BY"
    RETURN f.name AS funding
    """
    return [record["funding"] for record in session.run(query)]


def get_application_officers(session):
    query = """
    MATCH (s:Entity {name: "Training to Farmers"})
          -[r:RELATED_TO]->(o:Entity)
    WHERE r.type = "APPLICATION_SUBMITTED_TO"
    RETURN o.name AS officer, r.details AS details
    ORDER BY officer
    """
    return [
        {"officer": record["officer"], "details": record["details"]}
        for record in session.run(query)
    ]


def get_farmer_preferences(session):
    query = """
    MATCH (s:Entity {name: "Training to Farmers"})
          -[r:RELATED_TO]->(f:Entity)
    WHERE r.type IN ["PREFERENCE_FOR", "ALLOCATES"]
    RETURN f.name AS farmer_category,
           r.type AS relationship,
           r.details AS details
    """
    return [
        {
            "farmer_category": record["farmer_category"],
            "relationship": record["relationship"],
            "details": record["details"]
        }
        for record in session.run(query)
    ]


# NEW: Search scheme information using farmer details

def search_farmer_schemes(session, district=None, crop=None, category=None):

    query = """
    MATCH (s:Entity {name: "Training to Farmers"})

    OPTIONAL MATCH (s)-[district_rel:RELATED_TO {type: "APPLICABLE_IN"}]->(d:Entity)
    OPTIONAL MATCH (s)-[crop_rel:RELATED_TO {type: "APPLIES_TO_CROP"}]->(c:Entity)

    OPTIONAL MATCH (s)-[preference_rel:RELATED_TO]->(f:Entity)
    WHERE preference_rel.type IN ["PREFERENCE_FOR", "ALLOCATES"]

    WITH s,
         collect(DISTINCT d.name) AS districts,
         collect(DISTINCT c.name) AS crops,
         collect(DISTINCT {
             category: f.name,
             relationship: preference_rel.type,
             details: preference_rel.details
         }) AS preferences

    RETURN s.name AS scheme,
           districts,
           crops,
           preferences
    """

    record = session.run(query).single()

    if not record:
        return []

    districts = record["districts"]
    crops = record["crops"]
    preferences = record["preferences"]

    # Apply filters in Python so missing graph links do not cause false matches.
    if district and not any(
        district.lower() == item.lower() for item in districts
    ):
        return []

    if crop and not any(
        crop.lower() == item.lower() for item in crops
    ):
        return []

    if category:
        matching_category = [
            item for item in preferences
            if item["category"]
            and category.lower() in item["category"].lower()
        ]
        if not matching_category:
            return []

    return [{
        "scheme": record["scheme"],
        "districts": districts,
        "crops": crops,
        "preferences": preferences,
        "funding": get_funding_pattern(session),
        "department": get_department(session),
        "beneficiaries": get_beneficiaries(session),
        "officers": get_application_officers(session)
    }]


if __name__ == "__main__":
    driver = get_driver()

    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            results = search_farmer_schemes(
                session,
                district="Coimbatore",
                crop="Maize",
            )
            print(results)
    finally:
        driver.close()
