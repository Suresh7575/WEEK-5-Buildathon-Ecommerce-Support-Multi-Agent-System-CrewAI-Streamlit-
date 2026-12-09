
from crewai import Agent, Crew, Process, Task
from crewai.tools import tool
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource

import crewai_tools
import dotenv
import fastapi
import streamlit

print("All important imports successful!")

print("CrewAI:", Process.sequential)
print("StringKnowledgeSource:", StringKnowledgeSource)
print("CrewAI Tools:", crewai_tools.__name__)
print("FastAPI:", fastapi.__version__)
print("Streamlit:", streamlit.__version__)
