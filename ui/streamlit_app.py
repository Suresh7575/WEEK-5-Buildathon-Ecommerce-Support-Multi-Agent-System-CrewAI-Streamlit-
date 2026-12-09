
import requests
import streamlit as st
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Ecommerce Support Assistant",
    page_icon="🛒",
    layout="wide"
)

# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000/support/chat"

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_status" not in st.session_state:
    st.session_state.api_status = None


# --------------------------------------------------
# API HEALTH CHECK
# --------------------------------------------------

def check_api_health():

    try:
        response = requests.get(
            "http://127.0.0.1:8000/health",
            timeout=5
        )

        if response.status_code == 200:
            return True

        return False

    except requests.exceptions.RequestException:
        return False


# --------------------------------------------------
# CUSTOMER SUPPORT API
# --------------------------------------------------

def get_support_response(customer_query):

    try:
        response = requests.post(
            API_URL,
            json={
                "customer_query": customer_query
            },
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        return result.get(
            "response",
            "The API did not return a response."
        )

    except requests.exceptions.Timeout:
        return (
            "The request took too long. "
            "Please try again."
        )

    except requests.exceptions.ConnectionError:
        return (
            "Unable to connect to the FastAPI backend. "
            "Please check whether the API server is running."
        )

    except requests.exceptions.HTTPError as error:

        try:
            details = response.json()
        except ValueError:
            details = str(error)

        return f"API Error: {details}"

    except requests.exceptions.RequestException as error:
        return f"Request Error: {error}"


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("🛒 AI Ecommerce Customer Support Assistant")

st.caption(
    "Multi-Agent Customer Support System powered by "
    "CrewAI, FastAPI and Streamlit"
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("System Dashboard")

    if check_api_health():

        st.success("FastAPI Backend: Connected")

    else:

        st.error("FastAPI Backend: Offline")

    st.divider()

    st.subheader("AI Agents")

    st.write("1. Ecommerce Operations Manager")
    st.write("2. Order Management Specialist")
    st.write("3. Customer Support Specialist")

    st.divider()

    st.subheader("Supported Features")

    st.write("📦 Order Status")
    st.write("🚚 Shipping and Delivery")
    st.write("↩️ Return Policy")
    st.write("💰 Refund Information")
    st.write("📚 FAQ Knowledge Base")
    st.write("⚠️ Issue Escalation")

    st.divider()

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []

        st.rerun()

    st.caption("Buildathon Project | Version 1.0.0")


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

st.subheader("Customer Conversation")

if not st.session_state.messages:

    st.info(
        "Welcome! Enter your ecommerce support question below "
        "to get started."
    )

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":
            st.caption(
                f"Generated at: {message['time']}"
            )


# --------------------------------------------------
# CUSTOMER INPUT
# --------------------------------------------------

customer_query = st.chat_input(
    "Ask about your order, delivery, returns or refunds..."
)



# --------------------------------------------------
# PROCESS CUSTOMER QUERY
# --------------------------------------------------

if customer_query:

    # Save customer message
    st.session_state.messages.append({
        "role": "user",
        "content": customer_query
    })

    with st.chat_message("user"):
        st.markdown(customer_query)

    # Retrieve previous conversation messages
    previous_messages = st.session_state.messages[:-1][-16:]

    conversation_context = "\n".join(
        f"{'Customer' if msg['role'] == 'user' else 'Assistant'}: "
        f"{msg['content']}"
        for msg in previous_messages
    )

    # Build contextual query
    if conversation_context:

        contextual_query = (
            "Previous customer conversation:\n"
            f"{conversation_context}\n\n"
            "Latest customer message:\n"
            f"{customer_query}\n\n"
            "Continue the conversation using the previous context. "
            "Do not ask the customer to repeat information already provided. "
            "Use available tools to verify order information."
        )

    else:
        contextual_query = customer_query

    # Call CrewAI backend
    with st.chat_message("assistant"):

        with st.spinner(
            "AI agents are investigating your request..."
        ):

            answer = get_support_response(contextual_query)

        st.markdown(answer)

        response_time = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        st.caption(
            f"Generated at: {response_time}"
        )

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "time": response_time
    })
