
from crewai import Crew, Task, Process

from app.agents.agents import create_agents
from app.config import OPENAI_API_KEY
from app.rag.knowledge import load_ecommerce_knowledge


def run_customer_support(customer_query: str):

    managing_agent, order_agent, support_agent = create_agents()

    knowledge_source = load_ecommerce_knowledge()

    # --------------------------------------------------
    # TASK 1: ORDER INVESTIGATION
    # --------------------------------------------------

    order_task = Task(
        description=(
            "Analyze this customer query:\n"
            "{customer_query}\n\n"

            "Determine whether the customer requires "
            "a specific order investigation.\n\n"

            "RULES:\n"
            "1. Investigate order status or delivery only "
            "when the customer asks for order-specific information.\n"
            "2. If an order ID is provided, use the order status tool.\n"
            "3. If an order-specific lookup is requested but "
            "the order ID is missing, ask for the order ID.\n"
            "4. For general return policies, refund procedures "
            "or FAQ questions, do not ask for an order ID.\n"
            "5. Do not investigate returns or refunds.\n"
            "6. Never invent order details or tracking information.\n"
            "7. If an order cannot be located, report that "
            "further investigation may be required.\n"
        ),
        expected_output=(
            "A concise order investigation result, or confirmation "
            "that no order-specific investigation is required."
        ),
        agent=order_agent
    )

    # --------------------------------------------------
    # TASK 2: CUSTOMER SUPPORT INVESTIGATION
    # --------------------------------------------------

    support_task = Task(
        description=(
            "Review the customer query:\n"
            "{customer_query}\n\n"

            "Review the order investigation result.\n\n"

            "Identify the customer's primary intent.\n\n"

            "STRICT TOOL ROUTING:\n"

            "- For general refund process questions, use the "
            "refund information tool. An order ID is NOT required.\n"

            "- For general return policy questions, use the "
            "return policy tool. Use category 'general' if "
            "the product category is not provided.\n"

            "- Do not call return or refund tools for unrelated "
            "order status or delivery questions.\n"

            "- For customer requests to add products to their cart, "
            "use the Append Item to Ecommerce Cart tool.\n"

            "- Required cart information: marketplace, seller SKU, "
            "product name, quantity and unit price.\n"

            "- If any required cart information is missing, ask "
            "the customer for the missing details before calling "
            "the cart tool.\n"

            "- Never invent product details, SKU or prices.\n"

            "- Confirm the Cart ID and total price after "
            "successful cart addition.\n\n"

            "ORDER-SPECIFIC QUESTIONS:\n"

            "- If the customer requests a specific order or "
            "refund status and the order ID is missing, "
            "ask for the order ID.\n"

            "- If the customer asks only about the general "
            "refund process, explain it without requesting "
            "an order ID.\n"

            "- Never claim to verify an actual refund status "
            "because no refund-status lookup tool is available.\n\n"

            "AUTOMATIC GMAIL ESCALATION:\n"

            "- If a customer issue genuinely cannot be resolved "
            "using available tools, FAQ documents or documented "
            "policies, trigger Gmail escalation.\n"

            "- Do not escalate questions that have already "
            "been resolved.\n"

            "- Do not escalate merely because an order ID "
            "or other essential information is missing. "
            "Ask the customer for the missing information first.\n"

            "- Do not escalate general return or refund questions "
            "that can be answered using the available tools.\n"

            "- Do not escalate normal order queries when the "
            "order lookup tool provides the requested information.\n"

            "- Before escalation, summarize the investigation "
            "performed and explain why further support is required.\n"

            "- Use the Send Gmail Escalation tool with these details:\n"
            "  1. Original customer query.\n"
            "  2. Issue description.\n"
            "  3. Investigation performed.\n"
            "  4. Reason for escalation.\n"
            "  5. Recommended next action.\n"
            "  6. Marketplace, if available.\n"
            "  7. Order ID, if available.\n"

            "- Never invent customer, order, marketplace or "
            "investigation details.\n"

            "- If marketplace or order ID is unavailable, "
            "use the default value supported by the tool.\n"

            "- Trigger the Gmail tool only once per unresolved "
            "customer issue.\n"

            "- If the Gmail tool returns ESCALATION_SUCCESS, "
            "record that the escalation email was sent successfully.\n"

            "- If the Gmail tool returns ESCALATION_FAILED, "
            "record that the email could not be sent.\n"

            "- Never claim that an escalation email was sent "
            "without a successful Gmail tool result.\n\n"

            "Use the FAQ knowledge base when relevant.\n"
            "Do not add unrelated policies.\n"
            "Never invent information."
        ),
        expected_output=(
            "A concise investigation result addressing the "
            "customer's primary concern. If escalation is "
            "necessary, include the actual Gmail tool result."
        ),
        agent=support_agent,
        context=[order_task]
    )

    # --------------------------------------------------
    # TASK 3: OPERATIONS MANAGER QUALITY REVIEW
    # --------------------------------------------------

    manager_task = Task(
        description=(
            "Act as the Ecommerce Operations Manager.\n\n"

            "Original customer query:\n"
            "{customer_query}\n\n"

            "Review both agent investigation results.\n\n"

            "Prepare one concise, professional customer response.\n\n"

            "QUALITY RULES:\n"

            "1. Answer only the customer's actual question.\n"

            "2. Include only relevant verified information.\n"

            "3. Do not include unrelated return or refund policies.\n"

            "4. Request an order ID only when a specific "
            "order investigation or refund-status lookup is needed.\n"

            "5. Never request an order ID for a general refund "
            "process or return policy explanation.\n"

            "6. If an order cannot be located, explain that "
            "further investigation or escalation is needed.\n"

            "7. Do not invent information or commitments.\n"

            "8. Avoid unnecessary greetings, signatures and placeholders.\n"

            "9. Confirm Gmail escalation only when the Support Agent's "
            "actual tool result explicitly contains ESCALATION_SUCCESS.\n"

            "10. If escalation email sending failed, clearly explain "
            "that the email could not be sent.\n"

            "11. Never claim an escalation email was sent without "
            "a successful Gmail tool result.\n"

            "12. If escalation is successful, briefly inform the "
            "customer that the issue has been forwarded for "
            "further investigation.\n"

            "13. Do not expose internal technical credentials, "
            "OAuth tokens or implementation details to customers."
        ),
        expected_output=(
            "A concise, accurate and customer-ready response "
            "that directly addresses the customer's question "
            "and accurately reports any escalation result."
        ),
        agent=managing_agent,
        context=[order_task, support_task]
    )

    # --------------------------------------------------
    # CREW CONFIGURATION
    # --------------------------------------------------

    ecommerce_crew = Crew(
        agents=[
            order_agent,
            support_agent,
            managing_agent
        ],
        tasks=[
            order_task,
            support_task,
            manager_task
        ],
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

    # --------------------------------------------------
    # EXECUTE CUSTOMER SUPPORT WORKFLOW
    # --------------------------------------------------

    result = ecommerce_crew.kickoff(
        inputs={
            "customer_query": customer_query
        }
    )

    return result
