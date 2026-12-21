
import json

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from backend.graph_query import (
    get_driver,
    search_farmer_schemes
)


# ==================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==================================================

load_dotenv()


# ==================================================
# 2. INITIALIZE OPENAI MODEL
# ==================================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# ==================================================
# 3. DEFINE FARMER DETAILS
# ==================================================

class FarmerDetails(BaseModel):

    district: str | None = Field(
        default=None,
        description="District name in Tamil Nadu"
    )

    crop: str | None = Field(
        default=None,
        description="Crop grown by the farmer"
    )

    category: str | None = Field(
        default=None,
        description="Farmer category such as women farmer or small farmer"
    )


# ==================================================
# 4. DETECT QUESTION LANGUAGE
# ==================================================

def detect_language(question: str) -> str:

    """
    Detect Tamil using Tamil Unicode characters.

    Tamil script  -> Tamil
    Other scripts -> English

    Note: Tanglish is treated as English in this version.
    """

    for character in question:

        if "\u0B80" <= character <= "\u0BFF":
            return "Tamil"

    return "English"


# ==================================================
# 5. FARMER DETAIL EXTRACTION PROMPT
# ==================================================

intent_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a language understanding assistant
        for a Tamil Nadu government scheme application.

        Extract the following details:

        1. District
        2. Crop
        3. Farmer category

        The farmer may communicate in:

        - English
        - Tamil
        - Tanglish

        Return extracted values in English.

        Use official district and crop names when
        they are clearly identifiable.

        Do not guess missing details.

        If a detail is not mentioned or cannot be
        identified confidently, return None.

        Do not answer the farmer's question.
        Only extract the details.
        """
    ),

    ("human", "{question}")

])


# ==================================================
# 6. STRUCTURED EXTRACTION CHAIN
# ==================================================

intent_chain = (
    intent_prompt
    | llm.with_structured_output(FarmerDetails)
)


# ==================================================
# 7. EXTRACT FARMER DETAILS
# ==================================================

def extract_farmer_details(question: str):

    details = intent_chain.invoke({

        "question": question

    })

    return details


# ==================================================
# 8. RETRIEVE MATCHING SCHEMES FROM NEO4J
# ==================================================

def retrieve_farmer_schemes(question: str):

    farmer = extract_farmer_details(question)

    driver = get_driver()

    try:

        with driver.session() as session:

            schemes = search_farmer_schemes(

                session,

                district=farmer.district,

                crop=farmer.crop,

                # Farmer category is not used as a
                # mandatory search filter.
                category=None

            )

            return {

                "farmer_details": farmer.model_dump(),

                "schemes": schemes

            }

    finally:

        driver.close()


# ==================================================
# 9. ANSWER GENERATION PROMPT
# ==================================================

answer_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a reliable government scheme
        information assistant for farmers in Tamil Nadu.

        Your task is to explain scheme information
        supplied by the Neo4j database.

        ------------------------------------------
        LANGUAGE RULES
        ------------------------------------------

        1. Follow the Required Response Language
           supplied in the user message.

        2. If Required Response Language is English,
           answer ONLY in English.

        3. If Required Response Language is Tamil,
           answer ONLY in Tamil.

        4. Do not switch languages.

        5. Do not mix English and Tamil.

        6. Use simple and clear language.

        ------------------------------------------
        ACCURACY RULES
        ------------------------------------------

        1. Use only the supplied database information.
        2. Never invent scheme names or benefits.
        3. Never claim that a farmer is officially approved.
        4. Never say a farmer can definitely apply.
        5. Never invent eligibility requirements.
        6. If information is missing, say that the
           published scheme details do not specify it.
        7. Never invent application officers or procedures.
        8. Do not provide officer names in your answer.
           Officers are displayed separately.
        9. Do not describe funding as a direct cash payment.
        10. Do not describe allocation provisions as
            guaranteed individual benefits.
        11. Never claim that the database contains
            every government scheme in Tamil Nadu.

        ------------------------------------------
        FUNDING ACCURACY RULES
        ------------------------------------------

        12. Never interpret ambiguous funding details.

        13. If the database says:

            "Rs.300 per farmer for 2 days"

            Repeat this information without changing
            its meaning.

        14. Do not claim that Rs.300 is:
            - The total amount for both days.
            - An amount given every day.
            - A guaranteed payment to each farmer.

        15. If the farmer asks whether Rs.300 is
            provided per day or for both days,
            explain that the published scheme details
            do not specify this.

        16. Never calculate or assume a daily amount.

        17. Recommend checking with the Agriculture
            Department for clarification when necessary.

        ------------------------------------------
        ELIGIBILITY AND PREFERENCE RULES
        ------------------------------------------

        18. All maize-growing farmers are described
            as eligible in the listed districts.

        19. Small and marginal farmers receive preference.
            They are not the only eligible farmers.

        20. The 24% SC/ST provision and 20% women farmer
            provision are allocation provisions.

        21. Do not present these percentages as
            guaranteed individual benefits.

        22. Blank eligibility fields must not be treated
            as additional eligibility requirements.

        ------------------------------------------
        RESPONSE STYLE
        ------------------------------------------

        Explain only the information relevant to
        the farmer's question.

        If the farmer asks about funding, focus on funding.

        If the farmer asks about eligibility, explain
        only the eligibility information available.

        Do not add unsupported facts.

        Do not use outside knowledge.

        If the database does not contain the answer,
        clearly say so.
        """
    ),

    (
        "human",
        """
        Farmer's original question:
        {question}

        Required Response Language:
        {language}

        Farmer details:
        {farmer_details}

        Scheme information retrieved from Neo4j:
        {scheme_data}

        Answer using only the supplied information.

        Your entire answer MUST be in the Required
        Response Language.
        """
    )

])


# ==================================================
# 10. ANSWER GENERATION CHAIN
# ==================================================

answer_chain = answer_prompt | llm


# ==================================================
# 11. MAIN CHATBOT FUNCTION
# ==================================================

def chat_with_farmer(question: str):

    # Detect language before generating the answer

    language = detect_language(question)

    # Retrieve matching schemes

    result = retrieve_farmer_schemes(question)

    farmer_details = result["farmer_details"]

    schemes = result["schemes"]

    # ----------------------------------------------
    # HANDLE NO MATCHING SCHEME
    # ----------------------------------------------

    if not schemes:

        if language == "Tamil":

            no_match_answer = (
                "தற்போதைய தரவுத்தளத்தில் பொருந்தக்கூடிய "
                "திட்டம் எதுவும் கிடைக்கவில்லை. "
                "இதனால் வேறு அரசு திட்டங்கள் இல்லை "
                "என்று அர்த்தமல்ல."
            )

        else:

            no_match_answer = (
                "No matching scheme was found in the "
                "current database. This does not mean "
                "that no government scheme exists."
            )

        return {

            "question": question,

            "farmer_details": farmer_details,

            "schemes": [],

            "answer": no_match_answer,

            "official_details": []

        }

    # ----------------------------------------------
    # PREPARE DATABASE INFORMATION
    # ----------------------------------------------

    scheme_data = json.dumps(

        schemes,

        ensure_ascii=False,

        indent=2

    )

    # ----------------------------------------------
    # GENERATE ANSWER
    # ----------------------------------------------

    response = answer_chain.invoke({

        "question": question,

        "language": language,

        "farmer_details": json.dumps(

            farmer_details,

            ensure_ascii=False

        ),

        "scheme_data": scheme_data

    })

    # ----------------------------------------------
    # PREPARE OFFICIAL DETAILS
    # ----------------------------------------------

    official_details = []

    for scheme in schemes:

        official_details.append({

            "scheme": scheme["scheme"],

            "funding": scheme["funding"],

            "department": scheme["department"],

            "preferences": scheme["preferences"],

            "officers": scheme["officers"],

            "districts": scheme["districts"],

            "crops": scheme["crops"],

            "beneficiaries": scheme["beneficiaries"]

        })

    # ----------------------------------------------
    # RETURN FINAL RESPONSE
    # ----------------------------------------------

    return {

        "question": question,

        "language": language,

        "farmer_details": farmer_details,

        "schemes": schemes,

        "answer": response.content,

        "official_details": official_details

    }
