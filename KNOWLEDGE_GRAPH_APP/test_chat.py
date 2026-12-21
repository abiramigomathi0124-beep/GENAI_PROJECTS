
from backend.chat_service import chat_with_farmer


question = "I am a maize farmer in Coimbatore. What schemes are available for me?"

print("Starting chatbot test...")

result = chat_with_farmer(question)

print("\nFARMER DETAILS:")
print(result["farmer_details"])

print("\nAI RESPONSE:")
print(result["answer"])

print("\nOFFICIAL DATABASE DETAILS:")

for scheme in result["official_details"]:

    print("\nScheme:", scheme["scheme"])
    print("Funding:", scheme["funding"])
    print("Department:", scheme["department"])

    print("\nFarmer preferences and allocations:")

    for preference in scheme["preferences"]:
        print(
            preference["category"],
            "-",
            preference["details"]
        )

    print("\nApplication officers:")

    for officer in scheme["officers"]:
        print(
            officer["officer"],
            "-",
            officer["details"]
        )
