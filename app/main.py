
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Ecommerce Support Multi-Agent API",
    description="FastAPI backend for the CrewAI ecommerce customer support system",
    version="1.0.0"
)


# -----------------------------
# API Response Models
# -----------------------------

class HealthResponse(BaseModel):
    status: str
    message: str


class SupportRequest(BaseModel):
    customer_query: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Customer's ecommerce support question"
    )

    @field_validator("customer_query")
    @classmethod
    def validate_customer_query(cls, value):
        value = value.strip()

        if len(value) < 3:
            raise ValueError("Please enter a valid customer query.")

        return value


class SupportResponse(BaseModel):
    status: str
    customer_query: str
    response: str


# -----------------------------
# Root Endpoint
# -----------------------------

@app.get("/")
def root():
    return {
        "application": "Ecommerce Support Multi-Agent API",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
        "health_check": "/health"
    }


# -----------------------------
# Health Check
# -----------------------------

@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        message="Ecommerce Support API is running."
    )


# -----------------------------
# Customer Support Chat
# -----------------------------

@app.post("/support/chat", response_model=SupportResponse)
def customer_support(request: SupportRequest):

    try:
        # Import the CrewAI workflow
        from app.crew import run_customer_support

        logger.info("Received customer query: %s", request.customer_query)

        # Execute the manager-led CrewAI workflow
        result = run_customer_support(request.customer_query)

        # Extract the final CrewAI response
        response_text = getattr(result, "raw", None)

        if response_text is None:
            response_text = str(result)

        logger.info("CrewAI workflow completed successfully.")

        return SupportResponse(
            status="success",
            customer_query=request.customer_query,
            response=str(response_text)
        )

    except Exception as error:
        logger.exception("Customer support workflow failed.")
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )