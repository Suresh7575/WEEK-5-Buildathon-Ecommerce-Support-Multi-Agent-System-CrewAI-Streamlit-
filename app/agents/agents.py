
from crewai import Agent, LLM

from app.config import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    validate_config
)

from app.tools.ecommerce_tools import (
    check_order_status,
    get_return_policy,
    get_refund_information,
    append_cart_item
)

from app.tools.gmail_tools import send_gmail_escalation

validate_config()

# Shared language model
llm = LLM(
    model=f"openai/{OPENAI_MODEL}",
    api_key=OPENAI_API_KEY,
    temperature=0
)


def create_agents():

    # Agent 1: Operations Manager
    managing_agent = Agent(
        role="Ecommerce Operations Manager",
        goal=(
            "Coordinate ecommerce support operations, "
            "review responses and ensure accurate resolutions."
        ),
        backstory=(
            "You are an experienced ecommerce operations "
            "manager specializing in marketplace operations "
            "and customer experience."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    # Agent 2: Order Management Specialist
    order_agent = Agent(
        role="Ecommerce Order Management Specialist",
        goal=(
            "Investigate order-related customer queries "
            "using available order management tools."
        ),
        backstory=(
            "You specialize in ecommerce order processing, "
            "shipment tracking, delivery exceptions and "
            "order cancellations."
        ),
        tools=[
            check_order_status
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    # Agent 3: Customer Support Specialist
    support_agent = Agent(
        role="Ecommerce Customer Support Specialist",
        goal=(
            "Provide accurate customer support and automatically "
            "escalate unresolved ecommerce issues through Gmail."
        ),
        backstory=(
            "You are an experienced ecommerce customer support "
            "specialist. You communicate clearly, show empathy "
            "and follow documented policies. You can investigate "
            "orders, explain returns and refunds, add products "
            "to carts, and send Gmail escalations when an issue "
            "cannot be resolved."
        ),
        tools=[
            get_return_policy,
            get_refund_information,
            append_cart_item,
            send_gmail_escalation
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    return managing_agent, order_agent, support_agent
