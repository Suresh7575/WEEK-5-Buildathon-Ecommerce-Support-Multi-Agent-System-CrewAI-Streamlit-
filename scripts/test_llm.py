
from crewai import LLM
from app.config import OPENAI_API_KEY, OPENAI_MODEL, validate_config

validate_config()

llm = LLM(
    model=f"openai/{OPENAI_MODEL}",
    api_key=OPENAI_API_KEY,
    temperature=0
)

response = llm.call(
    messages=[
        {
            "role": "user",
            "content": "Reply with exactly: CrewAI OpenAI connection successful."
        }
    ]
)

print("\n========== LLM TEST RESULT ==========")
print(response)
print("=====================================")
