
from crewai import Agent, Crew, Process, Task

from app.config import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    validate_config
)

from app.rag.knowledge import load_ecommerce_knowledge

validate_config()

print("\n===== ECOMMERCE RAG KNOWLEDGE TEST =====")

# Load the FAQ knowledge source
knowledge_source = load_ecommerce_knowledge()

print("FAQ document loaded successfully.")

# Create the test agent
agent = Agent(
    role="Ecommerce Knowledge Specialist",
    goal="Answer customer support questions using the FAQ knowledge base.",
    backstory=(
        "You are an ecommerce support specialist. "
        "Use the provided knowledge base to answer questions. "
        "Do not invent policies or information."
    ),
    llm=f"openai/{OPENAI_MODEL}",
    verbose=True,
    allow_delegation=False
)

# Create the test task
task = Task(
    description=(
        "Using the ecommerce FAQ knowledge base, explain "
        "the general refund process to a customer. "
        "Include the steps in the correct order. "
        "Do not add information that is not in the knowledge base."
    ),
    expected_output=(
        "A clear explanation of the refund process "
        "based on the FAQ knowledge."
    ),
    agent=agent
)

# Create a Crew with shared knowledge
crew = Crew(
    agents=[agent],
    tasks=[task],
    process=Process.sequential,
    knowledge_sources=[knowledge_source],
    embedder={
        "provider": "openai",
        "config": {
            "model": "text-embedding-3-small",
            "api_key": OPENAI_API_KEY
        }
    },
    verbose=True
)

print("\nStarting RAG knowledge retrieval test...\n")

result = crew.kickoff()

print("\n===== RAG TEST RESULT =====")
print(result.raw)
print("\n===== RAG TEST COMPLETED =====")
