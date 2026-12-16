
import os
import base64

from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OpenAI API key is missing. Check your .env file.")

if not os.getenv("LANGSMITH_API_KEY"):
    raise ValueError("LangSmith API key is missing. Check your .env file.")


# ==========================================
# 2. INITIALIZE GPT-4o MINI
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7
)


# ==========================================
# 3. PROMPT 1: BENEFITS OF YOGA
# ==========================================

yoga_prompt = ChatPromptTemplate.from_template("""
Explain the benefits of practising yoga regularly.

Cover flexibility, muscle strength, breathing,
stress reduction and overall health.

Keep the answer very brief, using only 3 to 5 lines.
Use simple English.
""")

yoga_response = (yoga_prompt | llm).invoke({})

print("\n========== PROMPT 1: YOGA BENEFITS ==========\n")
print(yoga_response.content)

yoga_tokens = yoga_response.usage_metadata.get("total_tokens", 0)
print(f"\nTotal Tokens Used: {yoga_tokens}")


# ==========================================
# 4. PROMPT 2: BENEFITS OF MEDITATION
# ==========================================

meditation_prompt = ChatPromptTemplate.from_template("""
Explain the benefits of meditation for the human brain
and mental health.

Cover concentration, emotional control,
stress reduction and better sleep.

Keep the answer very brief, using only 1 to 5 lines.
Use simple English.
""")

meditation_response = (meditation_prompt | llm).invoke({})

print("\n========== PROMPT 2: MEDITATION BENEFITS ==========\n")
print(meditation_response.content)

meditation_tokens = meditation_response.usage_metadata.get("total_tokens", 0)
print(f"\nTotal Tokens Used: {meditation_tokens}")


# ==========================================
# 5. PROMPT 3: CREATE AN IMAGE PROMPT
# ==========================================

image_prompt = ChatPromptTemplate.from_template("""
Write a detailed image-generation prompt for an infographic
about the benefits of meditation.

Image requirements:
- Show a peaceful person meditating in the centre.
- Place the benefits around the person.
- Include focus, emotional balance, stress relief,
  better sleep and mental clarity.
- Use short labels and simple descriptions.
- Use a clean, modern and attractive infographic design.
- Make all text easy to read.
""")

image_description_response = (image_prompt | llm).invoke({})

print("\n========== PROMPT 3: MEDITATION INFOGRAPHIC ==========\n")
print(image_description_response.content)

image_prompt_tokens = (
    image_description_response.usage_metadata.get("total_tokens", 0)
)
print(f"\nTotal Tokens Used: {image_prompt_tokens}")


# ==========================================
# 6. GENERATE THE ACTUAL IMAGE
# ==========================================

client = OpenAI()

image_response = client.images.generate(
    model="gpt-image-2.6-flare",
    prompt=image_description_response.content,
    size="1024x1024",
    quality="medium",
    n=1
)

image_data = base64.b64decode(image_response.data[0].b64_json)

with open("meditation_benefits.png", "wb") as image_file:
    image_file.write(image_data)

print("\nImage generated successfully!")
print("Saved as: meditation_benefits.png")

# Display image generation usage if returned by the API
image_usage = getattr(image_response, "usage", None)

if image_usage and getattr(image_usage, "total_tokens", None) is not None:
    print(f"Image Generation Tokens Used: {image_usage.total_tokens}")
else:
    print("Image generation token usage was not returned.")
