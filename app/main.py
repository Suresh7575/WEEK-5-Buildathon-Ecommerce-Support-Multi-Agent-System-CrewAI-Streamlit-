
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Ecommerce Support Multi-Agent API",
    description="API for the CrewAI ecommerce customer support system",
    version="1.0.0"
)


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


class SupportResponse(BaseModel):
    status: str
    customer_query: str
    response: str


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        message="Ecommerce Support API is running."
    )


@app.post("/support/chat", response_model=SupportResponse)
def customer_support(request: SupportRequest):
    from app.crew import run_customer_support

    result = run_customer_support(request.customer_query)

    return SupportResponse(
        status="success",
        customer_query=request.customer_query,
        response=result.raw
    )
