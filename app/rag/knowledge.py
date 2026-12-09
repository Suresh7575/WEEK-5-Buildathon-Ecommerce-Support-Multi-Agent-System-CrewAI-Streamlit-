
from pathlib import Path

from crewai.knowledge.source.string_knowledge_source import (
    StringKnowledgeSource
)

from app.config import PROJECT_ROOT


def load_ecommerce_knowledge():
    """
    Load the ecommerce FAQ document and create
    a CrewAI string knowledge source.
    """

    faq_path = (
        PROJECT_ROOT
        / "data"
        / "faq_docs"
        / "ecommerce_faq.txt"
    )

    if not faq_path.exists():
        raise FileNotFoundError(
            f"Ecommerce FAQ document not found: {faq_path}"
        )

    content = faq_path.read_text(encoding="utf-8")

    if not content.strip():
        raise ValueError("The ecommerce FAQ document is empty.")

    knowledge_source = StringKnowledgeSource(
        content=content
    )

    return knowledge_source
