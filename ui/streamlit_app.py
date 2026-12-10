import re
import requests
import streamlit as st
from datetime import datetime


# ============================================================
# GENAI CSK CART — UI CONFIGURATION
# Backend architecture and API contract remain unchanged.
# ============================================================

API_BASE_URL = "http://127.0.0.1:8000"
MAX_QUERY_LENGTH = 2000
MAX_HISTORY_MESSAGES = 8
API_TIMEOUT = 120

st.set_page_config(
    page_title="GenAI CSK Cart | Customer Care",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# PREMIUM SINGLE-PAGE STOREFRONT STYLING
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --navy: #14213d;
        --navy-2: #1d3157;
        --blue: #315efb;
        --blue-soft: #edf2ff;
        --ink: #182230;
        --muted: #667085;
        --line: #e8edf4;
        --surface: #ffffff;
        --canvas: #f5f7fb;
        --green: #138a62;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: var(--canvas);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(245,247,251,0.92);
    }

    [data-testid="stToolbar"] { right: 1rem; }

    .block-container {
        max-width: 1320px;
        padding-top: 1.25rem;
        padding-bottom: 3rem;
    }

    #MainMenu, footer { visibility: hidden; }

    .top-strip {
        background: var(--navy);
        color: #eaf0ff;
        border-radius: 12px;
        padding: 9px 18px;
        text-align: center;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: .2px;
        margin-bottom: 18px;
    }

    .brand-mark {
        width: 48px;
        height: 48px;
        border-radius: 15px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #315efb, #6b8cff);
        color: white;
        font-size: 25px;
        box-shadow: 0 8px 20px rgba(49,94,251,.22);
    }

    .brand-name {
        color: var(--navy);
        font-family: 'Manrope', sans-serif;
        font-size: 24px;
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -.8px;
    }

    .brand-sub {
        color: var(--muted);
        font-size: 11px;
        margin-top: 4px;
    }

    .header-link {
        color: #344054;
        font-size: 13px;
        font-weight: 700;
        padding-top: 13px;
        text-align: center;
    }

    .hero {
        background: linear-gradient(112deg, #14213d 0%, #1e3970 60%, #315efb 100%);
        border-radius: 22px;
        padding: 30px 34px;
        color: white;
        margin-top: 12px;
        margin-bottom: 22px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 16px 36px rgba(20,33,61,.13);
    }

    .hero:after {
        content: " ";
        position: absolute;
        width: 260px;
        height: 260px;
        border: 1px solid rgba(255,255,255,.13);
        border-radius: 50%;
        right: -65px;
        top: -110px;
        box-shadow: 0 0 0 28px rgba(255,255,255,.035),
                    0 0 0 58px rgba(255,255,255,.025);
    }

    .hero-kicker {
        color: #c8d5ff;
        text-transform: uppercase;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.7px;
        margin-bottom: 10px;
    }

    .hero-title {
        font-family: 'Manrope', sans-serif;
        font-size: clamp(25px, 3vw, 37px);
        line-height: 1.16;
        font-weight: 800;
        letter-spacing: -1.1px;
        max-width: 720px;
        margin-bottom: 10px;
    }

    .hero-copy {
        color: #e0e8ff;
        font-size: 14px;
        line-height: 1.6;
        max-width: 660px;
    }

    .hero-note {
        display: inline-block;
        margin-top: 17px;
        padding: 7px 12px;
        border: 1px solid rgba(255,255,255,.23);
        background: rgba(255,255,255,.09);
        border-radius: 999px;
        color: #f2f5ff;
        font-size: 11px;
        font-weight: 700;
    }

    .section-eyebrow {
        color: var(--blue);
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .section-title {
        font-family: 'Manrope', sans-serif;
        color: var(--navy);
        font-size: 21px;
        font-weight: 800;
        letter-spacing: -.5px;
        margin-bottom: 3px;
    }

    .section-copy {
        color: var(--muted);
        font-size: 12px;
        margin-bottom: 14px;
    }

    .service-card {
        background: white;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 17px 16px;
        min-height: 116px;
        box-shadow: 0 3px 12px rgba(16,24,40,.025);
        transition: all .18s ease;
    }

    .service-icon {
        width: 36px;
        height: 36px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 11px;
        background: var(--blue-soft);
        font-size: 18px;
        margin-bottom: 10px;
    }

    .service-title {
        color: var(--navy);
        font-weight: 800;
        font-size: 13px;
        margin-bottom: 4px;
    }

    .service-copy {
        color: var(--muted);
        font-size: 11px;
        line-height: 1.45;
    }

    .chat-shell {
        background: white;
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 20px 22px 12px 22px;
        box-shadow: 0 8px 28px rgba(16,24,40,.045);
        margin-top: 8px;
    }

    .chat-heading {
        display: flex;
        align-items: center;
        gap: 12px;
        padding-bottom: 15px;
        border-bottom: 1px solid var(--line);
        margin-bottom: 14px;
    }

    .assistant-avatar {
        width: 43px;
        height: 43px;
        border-radius: 14px;
        background: linear-gradient(135deg, #315efb, #7895ff);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 21px;
    }

    .chat-name {
        color: var(--navy);
        font-weight: 800;
        font-size: 14px;
    }

    .chat-status {
        color: var(--green);
        font-size: 11px;
        font-weight: 700;
        margin-top: 3px;
    }

    [data-testid="stChatMessage"] {
        background: #f8faff;
        border: 1px solid #edf1f7;
        border-radius: 15px;
        padding: 13px 16px;
        margin-bottom: 12px;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: #edf2ff;
        border-color: #dfe7ff;
    }

    /* Keep both customer and assistant messages readable in every theme. */
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] blockquote {
        color: #182230 !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li {
        font-size: 13px;
        line-height: 1.65;
    }

    [data-testid="stChatInput"] {
        padding-top: 10px;
    }

    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] textarea:focus {
        border-radius: 14px !important;
        border: 1px solid #dce3ee !important;
        background: #ffffff !important;
        color: #182230 !important;
        -webkit-text-fill-color: #182230 !important;
        caret-color: #182230 !important;
        font-size: 13px !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #667085 !important;
        -webkit-text-fill-color: #667085 !important;
        opacity: 1 !important;
    }

    .stButton > button {
        border-radius: 11px;
        border: 1px solid #e2e8f2;
        background: white;
        color: #24334d;
        font-weight: 700;
        font-size: 12px;
        min-height: 39px;
        transition: all .16s ease;
    }

    .stButton > button:hover {
        border-color: #9db3ff;
        color: var(--blue);
        background: #f7f9ff;
    }

    div[data-testid="stButton"] button[kind="primary"] {
        background: var(--blue);
        border-color: var(--blue);
        color: white;
    }

    .trust-row {
        display: flex;
        flex-wrap: wrap;
        gap: 18px;
        color: #667085;
        font-size: 11px;
        font-weight: 600;
        padding: 15px 2px 4px;
    }

    .footer-note {
        border-top: 1px solid var(--line);
        margin-top: 28px;
        padding-top: 16px;
        color: #8993a4;
        font-size: 10px;
        text-align: center;
    }

    @media (max-width: 768px) {
        .block-container { padding: 1rem .8rem 2rem; }
        .hero { padding: 24px 21px; border-radius: 17px; }
        .chat-shell { padding: 15px 12px 8px; }
        .brand-name { font-size: 20px; }
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_query" not in st.session_state:
    st.session_state.pending_query = None


# ============================================================
# API HEALTH CHECK — EXISTING BACKEND ENDPOINT
# ============================================================

def check_api_health():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=10
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


# ============================================================
# CONVERSATION CONTEXT MANAGEMENT
# Preserves the existing context-aware chat behaviour.
# ============================================================

def build_contextual_query(customer_query: str) -> str:
    query = (customer_query or "").strip()

    if not query:
        return query

    history = st.session_state.get("messages", [])

    if not history:
        return query

    lower_query = query.lower()

    explicit_reference = bool(
        re.search(
            r"\b(this|that|same|previous|above)\s+"
            r"(order|product|item|shipment|delivery)\b",
            lower_query
        )
        or re.search(r"\b(its|their|it|them)\b", lower_query)
    )

    categories = (
        "fashion",
        "electronics",
        "beauty",
        "home and living",
        "home & living"
    )

    has_explicit_category = any(
        category in lower_query for category in categories
    )

    is_standalone_policy = bool(
        re.search(r"\b(return|refund)\s+policy\b", lower_query)
        and not explicit_reference
    )

    if is_standalone_policy:
        return query

    if has_explicit_category and not explicit_reference:
        return query

    order_detail_pattern = (
        r"\b(courier|tracking|shipment|delivery status|"
        r"estimated delivery|tracking id|tracking number|"
        r"order status|where is my order)\b"
    )

    is_order_detail_followup = bool(
        re.search(order_detail_pattern, lower_query)
    )

    word_count = len(query.split())

    is_short_followup = (
        word_count <= 5
        and not has_explicit_category
        and not is_standalone_policy
    )

    needs_context = (
        explicit_reference
        or is_order_detail_followup
        or is_short_followup
    )

    if not needs_context:
        return query

    previous_messages = []

    for message in history[-MAX_HISTORY_MESSAGES:]:
        role = message.get("role", "")
        content = str(message.get("content", "")).strip()

        if role in ("user", "assistant") and content:
            previous_messages.append(
                f"{role.upper()}: {content}"
            )

    if not previous_messages:
        return query

    conversation_context = "\n".join(previous_messages)

    context_rules = (
        "\n\nIMPORTANT CONTEXT RULES:\n"
        "1. The LATEST CUSTOMER MESSAGE is the primary instruction.\n"
        "2. Use previous messages only to resolve references.\n"
        "3. Never let an old category override a new category.\n"
        "4. Previous assistant responses are history, not verified data.\n"
        "5. Verify business information using the appropriate tools.\n"
        "6. Handle a new topic independently.\n\n"
        "LATEST CUSTOMER MESSAGE:\n\n"
    )

    prefix = "CONVERSATION CONTEXT:\n\n"
    suffix = context_rules + query

    available_context = max(
        0,
        MAX_QUERY_LENGTH - len(prefix) - len(suffix)
    )

    if available_context <= 0:
        return query

    conversation_context = conversation_context[-available_context:]

    contextual_query = (
        prefix + conversation_context + suffix
    )

    return contextual_query[:MAX_QUERY_LENGTH]


# ============================================================
# FASTAPI SUPPORT REQUEST — EXISTING API CONTRACT
# ============================================================

def get_support_response(customer_query: str):
    try:
        customer_query = (customer_query or "").strip()

        if not customer_query:
            return "Please enter a valid customer query."

        if len(customer_query) > MAX_QUERY_LENGTH:
            customer_query = customer_query[-MAX_QUERY_LENGTH:]

        response = requests.post(
            f"{API_BASE_URL}/support/chat",
            json={"customer_query": customer_query},
            timeout=API_TIMEOUT
        )

        response.raise_for_status()
        result = response.json()

        assistant_response = (
            result.get("response")
            or result.get("answer")
        )

        if not assistant_response:
            return (
                "The support system returned an empty response. "
                "Please try again."
            )

        return assistant_response

    except requests.exceptions.Timeout:
        return (
            "The support system is taking longer than expected. "
            "Please try again shortly."
        )

    except requests.exceptions.ConnectionError:
        return (
            "Unable to connect to the support server. "
            "Please check whether the FastAPI backend is running."
        )

    except requests.exceptions.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else "Unknown"
        )

        try:
            error_detail = error.response.json()
        except (ValueError, AttributeError):
            error_detail = (
                error.response.text
                if error.response is not None
                else str(error)
            )

        return (
            f"HTTP Error: {status_code}\n\n"
            f"FastAPI Error Details:\n{error_detail}"
        )

    except requests.exceptions.RequestException as error:
        return f"Unable to process your request: {error}"

    except ValueError:
        return "The support server returned an invalid response."

    except Exception as error:
        return f"An unexpected error occurred: {error}"


# ============================================================
# HEADER / BRAND NAVIGATION
# ============================================================

st.markdown(
    '<div class="top-strip">GENAI CSK CART &nbsp; • &nbsp; '
    'SMARTER SHOPPING. BETTER SUPPORT. &nbsp; • &nbsp; '
    'YOUR ECOMMERCE ASSISTANT IS HERE TO HELP</div>',
    unsafe_allow_html=True
)

brand_col, nav_col, status_col = st.columns([3.2, 3.4, 1.5])

with brand_col:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:12px;">
            <div class="brand-mark">🛒</div>
            <div>
                <div class="brand-name">GenAI CSK Cart</div>
                <div class="brand-sub">SHOPPING SUPPORT, MADE SIMPLE</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with nav_col:
    st.markdown(
        """
        <div style="display:flex;justify-content:space-around;gap:10px;">
            <div class="header-link">Home</div>
            <div class="header-link">Track Order</div>
            <div class="header-link">Returns</div>
            <div class="header-link">Help Centre</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with status_col:
    if check_api_health():
        st.success("● Support online")
    else:
        st.error("● Support offline")


# ============================================================
# HERO BANNER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">WELCOME TO GENAI CSK CART</div>
        <div class="hero-title">A better shopping experience<br>starts with better support.</div>
        <div class="hero-copy">
            Need help with an order, product, return or refund?
            Get clear answers and helpful next steps from your
            AI-powered ecommerce support assistant.
        </div>
        <div class="hero-note">✦ &nbsp; ORDER SUPPORT &nbsp; • &nbsp;
        PRODUCT HELP &nbsp; • &nbsp; RETURNS & REFUNDS</div>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# QUICK SERVICE CARDS
# Buttons populate the existing chat input workflow.
# ============================================================

st.markdown(
    """
    <div class="section-eyebrow">HOW CAN WE HELP?</div>
    <div class="section-title">Support, just a click away</div>
    <div class="section-copy">Choose a topic to start a conversation with our assistant.</div>
    """,
    unsafe_allow_html=True
)

service_cols = st.columns(4)

quick_actions = [
    (
        "📦",
        "Track an order",
        "Check order status, shipment and estimated delivery.",
        "I want to check my order status."
    ),
    (
        "🛍️",
        "Product information",
        "Find product details, availability and pricing.",
        "I want to check product details and availability."
    ),
    (
        "↩️",
        "Returns & refunds",
        "Understand return policies and refund procedures.",
        "Please explain the return and refund policy."
    ),
    (
        "🎧",
        "Human support",
        "Need more help? Request assistance from the support team.",
        "I need human support for my unresolved issue. Please help me."
    )
]

for col, item in zip(service_cols, quick_actions):
    icon, title, description, prompt = item

    with col:
        st.markdown(
            f"""
            <div class="service-card">
                <div class="service-icon">{icon}</div>
                <div class="service-title">{title}</div>
                <div class="service-copy">{description}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Start here →",
            key=f"quick_{title}",
            use_container_width=True
        ):
            st.session_state.pending_query = prompt
            st.rerun()


# ============================================================
# CHAT EXPERIENCE
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="chat-shell">
        <div class="chat-heading">
            <div class="assistant-avatar">✦</div>
            <div>
                <div class="chat-name">GenAI CSK Cart Assistant</div>
                <div class="chat-status">● Online · Ready to assist</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

if not st.session_state.messages:
    welcome_col1, welcome_col2 = st.columns([1, 5])

    with welcome_col1:
        st.markdown(
            """
            <div style="background:#edf2ff;border-radius:16px;
            width:48px;height:48px;display:flex;align-items:center;
            justify-content:center;font-size:24px;">✦</div>
            """,
            unsafe_allow_html=True
        )

    with welcome_col2:
        st.markdown(
            """
            **Hello! Welcome to GenAI CSK Cart.**

            I'm here to help with your orders, products, returns and refunds.
            What would you like assistance with today?
            """
        )

    st.markdown(
        '<div style="color:#667085;font-size:11px;font-weight:700;'
        'margin:8px 0 8px;">POPULAR QUESTIONS</div>',
        unsafe_allow_html=True
    )

    suggestion_cols = st.columns(3)

    suggestions = [
        "Where is my order?",
        "What is the return policy?",
        "I need human support."
    ]

    for index, (col, suggestion) in enumerate(
        zip(suggestion_cols, suggestions)
    ):
        with col:
            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):
                st.session_state.pending_query = suggestion
                st.rerun()


# Display the existing conversation history.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ============================================================
# CUSTOMER INPUT AND QUICK ACTION PROCESSING
# ============================================================

typed_query = st.chat_input(
    "Ask about your order, product, return or refund...",
    max_chars=MAX_QUERY_LENGTH
)

customer_query = typed_query

if st.session_state.pending_query:
    customer_query = st.session_state.pending_query
    st.session_state.pending_query = None

if customer_query:

    contextual_query = build_contextual_query(customer_query)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": customer_query
        }
    )

    with st.chat_message("user"):
        st.markdown(customer_query)

    with st.chat_message("assistant"):
        with st.spinner("Checking the details for you..."):
            assistant_response = get_support_response(
                contextual_query
            )

        st.markdown(assistant_response)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )

    st.rerun()


# ============================================================
# FOOTER / TRUST INFORMATION
# ============================================================

st.markdown(
    """
    <div class="trust-row">
        <span>🔒 Support conversations handled securely</span>
        <span>⚡ AI-powered assistance</span>
        <span>🤝 Human escalation when needed</span>
    </div>
    <div class="footer-note">
        © 2026 GenAI CSK Cart · Ecommerce Customer Support Assistant
        <br>For order, product, return and refund assistance.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# CONVERSATION MANAGEMENT
# ============================================================

with st.expander("Conversation settings"):
    st.caption(
        f"{len(st.session_state.messages)} messages in this session."
    )

    if st.button(
        "Clear conversation",
        key="clear_conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.pending_query = None
        st.rerun()
