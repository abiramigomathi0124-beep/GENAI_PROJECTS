
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

prompt = ChatPromptTemplate.from_template(
    "List exactly five South Indian breakfast dish names. "
    "Print only the names as a numbered list. "
    "Do not include descriptions or recipes."
)

chain = prompt | llm

response = chain.invoke({})

print(response.content)
