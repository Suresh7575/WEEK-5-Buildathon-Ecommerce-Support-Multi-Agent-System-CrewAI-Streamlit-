# AI Ecommerce Customer Support Assistant
## CrewAI Multi-Agent System with RAG, Streamlit, FastAPI, Excel and Gmail

An AI-powered ecommerce customer support application built with **CrewAI**, **Streamlit**, **FastAPI**, and **Retrieval-Augmented Generation (RAG)**. It routes customer queries to specialized agents, uses Excel workbooks for order and cart data, retrieves relevant FAQ knowledge, and can send Gmail escalations when an issue cannot be resolved using the available tools and documented policies.

> **Project status:** Core multi-agent workflow, FAQ retrieval, order lookup, cart updates, Streamlit interface, and Gmail API integration have been implemented. Run the escalation test before treating automatic escalation as fully verified.

---

## 1. Project objectives

- Build a multi-agent ecommerce customer support workflow.
- Identify the customer's intent and route the request to the appropriate specialist.
- Retrieve relevant information from an ecommerce FAQ knowledge base.
- Look up order information from an Excel workbook.
- Add products to a separate Excel cart workbook.
- Answer return-policy and refund-process questions.
- Escalate genuinely unresolved issues by email through the Gmail API.
- Provide a Streamlit chat interface backed by a FastAPI service.

## 2. Technology stack

| Component | Technology |
|---|---|
| Agent orchestration | CrewAI |
| Language model | OpenAI `gpt-4o-mini` |
| Embeddings | OpenAI `text-embedding-3-small` |
| User interface | Streamlit |
| Backend API | FastAPI |
| API server | Uvicorn |
| Knowledge retrieval | CrewAI Knowledge / RAG |
| Order and cart data | Excel (`openpyxl`) |
| Email escalation | Gmail API with Google OAuth |
| Configuration | Python `.env` file |

## 3. Multi-agent architecture

The workflow uses three specialized agents in a sequential CrewAI process.

### 1. Ecommerce Order Management Specialist
- Determines whether an order-specific investigation is required.
- Looks up order status and delivery information using the order workbook.
- Does not request an order ID for general FAQ, return-policy, or refund-process questions.

### 2. Ecommerce Customer Support Specialist
- Handles return-policy and refund-process questions.
- Adds products to the ecommerce cart using the cart tool.
- Uses the FAQ knowledge base where relevant.
- Triggers Gmail escalation when an issue genuinely cannot be resolved with the available tools, FAQ documents, or documented policies.

### 3. Ecommerce Operations Manager
- Reviews the outputs from the specialist agents.
- Produces one concise, professional customer-facing response.
- Confirms escalation only when the Gmail tool reports successful sending.

### Workflow

```text
Customer
   |
   v
Streamlit Chat UI
   |
   v
FastAPI Backend
   |
   v
CrewAI Multi-Agent Workflow
   |
   +--> Order Management Specialist
   |       |
   |       +--> Excel Order Lookup
   |
   +--> Customer Support Specialist
   |       |
   |       +--> FAQ / RAG Knowledge
   |       +--> Return Policy Tool
   |       +--> Refund Information Tool
   |       +--> Excel Cart Tool
   |       +--> Gmail Escalation Tool
   |
   +--> Ecommerce Operations Manager
           |
           v
     Final Customer Response
```

## 4. Main capabilities

### Order lookup
- Reads order records from `data/orders/ecommerce_orders.xlsx`.
- Verifies order details before responding.
- Returns available order and tracking information.
- Does not invent order status or tracking details.

### FAQ and RAG
- Retrieves relevant content from the ecommerce support knowledge base.
- Supports questions about documented order, shipping, return, and refund procedures.
- Uses retrieved information to support agent responses.

### Cart management
- Adds a product to `data/carts/cart_items.xlsx`.
- Records Cart ID, marketplace, date, Seller SKU, product name, quantity, unit price, total price, and status.
- Calculates the total price.
- Returns the generated Cart ID after a successful addition.

### Gmail escalation
- Uses the Gmail API to send an escalation email.
- Sends to the recipient configured in `ESCALATION_EMAIL_TO`.
- Includes the original query, issue description, investigation performed, escalation reason, recommended next action, and available marketplace/order details.
- Is intended for unresolved issues only.
- Does not claim that an email was sent unless the Gmail tool confirms success.

## 5. Project structure

The main project structure is:

```text
WEEK 5 - Buildathon Ecommerce Support Multi-Agent System
|
+-- app/
|   +-- agents/
|   |   +-- agents.py
|   |
|   +-- rag/
|   |   +-- knowledge.py
|   |
|   +-- tools/
|   |   +-- ecommerce_tools.py
|   |   +-- gmail_tools.py
|   |
|   +-- config.py
|   +-- crew.py
|   +-- main.py
|
+-- data/
|   +-- orders/
|   |   +-- ecommerce_orders.xlsx
|   |
|   +-- carts/
|       +-- cart_items.xlsx
|
+-- ui/
|   +-- streamlit_app.py
|
+-- scripts/
|   +-- test_crew.py
|   +-- test_tools.py
|
+-- .env
+-- .gitignore
+-- credentials.json
+-- token.json
```

The exact contents of the `scripts` and data folders may vary as the project develops. Do not commit `.env`, Google OAuth credentials, or token files.

## 6. Prerequisites

- Windows 10 or Windows 11
- Python 3.12
- A working OpenAI API key
- Google Cloud project with the Gmail API enabled (for email escalation)
- Google OAuth Desktop application credentials (for Gmail escalation)

## 7. Installation and configuration

Open **Windows Command Prompt (CMD)** and navigate to the project folder:

```cmd
cd /d "F:\Personal\GenAI Program\WEEK 5 · Buildathon Ecommerce Support Multi-Agent System (CrewAI + Streamlit)"
```

Activate the existing virtual environment:

```cmd
.venv\Scripts\activate
```

If setting up the project on a new computer, create a Python 3.12 virtual environment and install the project's dependencies from its dependency file, if one is maintained. The existing development environment uses Python 3.12.

### Environment variables

Create or update `.env` in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
ESCALATION_EMAIL_TO=your_escalation_recipient@example.com
```

Keep each variable on a separate line. Replace the example values with your own credentials. Do not share or commit this file.

The project configuration loads environment variables with `load_dotenv(override=True)` so the values in the project `.env` file take precedence over stale Windows environment variables.

### Gmail API setup

1. Enable the Gmail API in the Google Cloud project.
2. Configure the OAuth consent screen and add the required test user if the app is in testing mode.
3. Create OAuth credentials for a Desktop application.
4. Save the downloaded credentials file as `credentials.json` in the project root.
5. Complete the OAuth authorization flow when prompted by the application.
6. The generated `token.json` stores the authorization token for subsequent use.

The local OAuth redirect URI used in this project is:

```text
http://localhost:8080/
```

The Gmail API send test was successful during development. The full CrewAI unresolved-issue escalation path still needs an end-to-end test.

## 8. Run the application

The application requires **two separate CMD windows**: one for FastAPI and one for Streamlit.

### Terminal 1: Start FastAPI

Open CMD and run:

```cmd
cd /d "F:\Personal\GenAI Program\WEEK 5 · Buildathon Ecommerce Support Multi-Agent System (CrewAI + Streamlit)"
.venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API runs at:

```text
http://127.0.0.1:8000
```

Check the health endpoint:

```text
http://127.0.0.1:8000/health
```

Keep this terminal open.

### Terminal 2: Start Streamlit

Open a second CMD window and run:

```cmd
cd /d "F:\Personal\GenAI Program\WEEK 5 · Buildathon Ecommerce Support Multi-Agent System (CrewAI + Streamlit)"
.venv\Scripts\activate
streamlit run ui/streamlit_app.py
```

Streamlit normally opens at:

```text
http://localhost:8501
```

Keep both terminals running while using the application.

## 9. Run tests

Run these commands from the project root with the virtual environment activated.

### Tool tests

```cmd
python -m scripts.test_tools
```

### Multi-agent and RAG workflow test

```cmd
python -m scripts.test_crew
```

The Crew test exercises the configured customer query through the multi-agent workflow. Use test queries that match the scenario being verified.

### Suggested functional test scenarios

| Scenario | Expected behavior |
|---|---|
| Valid order ID | Retrieve matching order details from Excel |
| Invalid order ID | Report that the order could not be found |
| Order question without an ID | Ask the customer for the missing order ID |
| General return-policy question | Answer using the return-policy tool / FAQ |
| General refund-process question | Answer using the refund-information tool |
| Add item to cart with all required details | Append a row to the cart workbook and return a Cart ID |
| Cart request with missing required details | Ask for the missing details before using the cart tool |
| Unresolved support issue | Attempt Gmail escalation and report success only if confirmed |

## 10. Example cart request

```text
Please add 1 Laptop Stand to my Shopee cart.
Seller SKU: 600627005
Unit price: 899
```

A successful cart operation should return a Cart ID and the verified item details. The cart workbook is updated at:

```text
data/carts/cart_items.xlsx
```

## 11. Security and data handling

- Never commit `.env`, `credentials.json`, or `token.json`.
- Never paste API keys, OAuth client secrets, or access tokens into public repositories or community posts.
- Keep customer and order data out of public test logs and screenshots.
- Use test customer/order data when demonstrating the project.
- Restrict access to the Gmail account used for escalation.
- Review the recipient configured in `ESCALATION_EMAIL_TO` before enabling automatic escalation.

Ensure `.gitignore` includes at least:

```gitignore
.env
credentials.json
token.json
.venv/
__pycache__/
*.pyc
```

## 12. Current implementation status

| Feature | Status |
|---|---|
| CrewAI multi-agent workflow | Implemented and tested |
| FAQ / RAG retrieval | Implemented and tested |
| Excel order lookup | Implemented and tested |
| Return-policy tool | Implemented and tested |
| Refund-information tool | Implemented and tested |
| Excel cart addition | Implemented and tested |
| FastAPI backend | Implemented |
| Streamlit chat interface | Implemented and tested |
| Gmail API authorization and send test | Successfully tested |
| Gmail escalation through the unresolved-issue Crew workflow | Pending end-to-end verification |

## 13. Learning outcomes

This project provided hands-on experience with:

- Designing a multi-agent system with specialized responsibilities.
- Coordinating agents through CrewAI sequential task execution.
- Connecting agents to Python tools and Excel workbooks.
- Implementing RAG to ground customer support answers in FAQ content.
- Exposing an agent workflow through FastAPI.
- Building a chat interface with Streamlit.
- Integrating Gmail API using Google OAuth.
- Testing tool execution, agent routing, and customer-facing responses.
- Troubleshooting environment configuration and service startup.

---

**Project:** AI Ecommerce Customer Support Assistant  
**Program:** Week 5 Buildathon  
**Framework:** CrewAI + Streamlit + FastAPI + RAG
