# GenAI CSK Cart
## AI-Powered Ecommerce Customer Support Multi-Agent System

GenAI CSK Cart is a demonstration ecommerce customer-support application built with **CrewAI, FastAPI, Streamlit, Excel-based business data, Retrieval-Augmented Generation (RAG), and Gmail integration**.

The application is designed to help customers get assistance with common ecommerce operations, including:

- Order status and delivery enquiries
- Product information and availability
- Cart item additions
- Return-policy questions
- Refund-process questions
- Unresolved customer issues requiring human follow-up through Gmail

The project demonstrates how a multi-agent AI workflow can coordinate specialist agents, retrieve business information from structured files and knowledge sources, and present the result through a customer-facing chat interface.

> **Project type:** Learning / buildathon demonstration  
> **Primary interface:** Streamlit  
> **Backend API:** FastAPI  
> **Agent framework:** CrewAI  
> **Business data:** Excel workbooks  
> **Knowledge retrieval:** RAG  
> **Email escalation:** Gmail API

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Objectives](#2-project-objectives)
3. [Key Features](#3-key-features)
4. [Technology Stack](#4-technology-stack)
5. [System Architecture](#5-system-architecture)
6. [Multi-Agent Design](#6-multi-agent-design)
7. [Application Workflow](#7-application-workflow)
8. [Project Folder Structure](#8-project-folder-structure)
9. [Prerequisites](#9-prerequisites)
10. [Installation on Windows](#10-installation-on-windows)
11. [Environment Configuration](#11-environment-configuration)
12. [Gmail API Configuration](#12-gmail-api-configuration)
13. [Business Data Files](#13-business-data-files)
14. [Running the Application](#14-running-the-application)
15. [Using the Application](#15-using-the-application)
16. [Example Customer Questions](#16-example-customer-questions)
17. [Testing and Validation](#17-testing-and-validation)
18. [Important Business Rules](#18-important-business-rules)
19. [Error Handling and Reliability](#19-error-handling-and-reliability)
20. [Security and Privacy Considerations](#20-security-and-privacy-considerations)
21. [Current Scope and Limitations](#21-current-scope-and-limitations)
22. [Future Enhancements](#22-future-enhancements)
23. [Troubleshooting](#23-troubleshooting)
24. [Learning Outcomes](#24-learning-outcomes)
25. [Contributing](#25-contributing)
26. [License](#26-license)

---

## 1. Project Overview

Ecommerce customer-support teams regularly handle repetitive enquiries about orders, deliveries, product availability, returns, refunds, and unresolved complaints.

GenAI CSK Cart demonstrates an AI-assisted approach to these workflows. Instead of relying on one general-purpose chatbot for every task, the application uses a **hierarchical CrewAI setup** with a central manager and two specialist agents.

The manager analyses the customer request and delegates the required work:

- The **Order Management Specialist** handles order records, product lookups, and cart operations.
- The **Customer Support Specialist** handles FAQ and RAG knowledge, return/refund information, and Gmail escalation.
- The **Ecommerce Operations Manager** coordinates the specialists and consolidates their findings into one customer-facing response.

A FastAPI backend exposes the support workflow to the Streamlit application. The Streamlit frontend provides a single-page customer-facing experience branded as **GenAI CSK Cart**.

### What this project demonstrates

- Multi-agent orchestration using CrewAI
- Hierarchical manager-based task delegation
- Tool calling for structured ecommerce operations
- Excel workbooks as demonstration business data sources
- RAG-based knowledge retrieval
- Gmail API integration for human escalation
- FastAPI service development
- Streamlit UI development
- Conversation context handling
- Validation and error handling across application layers

---

## 2. Project Objectives

The main objectives are to:

1. Build an AI-powered ecommerce customer-support assistant.
2. Separate order operations from policy and customer-support responsibilities.
3. Allow a manager agent to select the appropriate specialist dynamically.
4. Retrieve order and product information from structured Excel data.
5. Add cart items only after validating the product and available stock.
6. Retrieve return and refund guidance from documented knowledge.
7. Escalate unresolved issues to a configured Gmail recipient.
8. Provide a clean, approachable, single-page customer interface.
9. Preserve accurate business information and avoid unsupported promises.

---

## 3. Key Features

### 3.1 Order management

Customers can ask questions such as:

- Where is my order?
- What is the current order status?
- What is the tracking ID?
- What is the estimated delivery date?

The Order Management Specialist uses the order lookup tool to retrieve available order details.

### 3.2 Product information

The Product Master lookup can retrieve available product information using the Seller SKU, including:

- Product name
- Marketplace
- Category
- Brand
- Available quantity
- Unit price
- Product status

The product marketplace and the order marketplace are treated as separate data fields. A mismatch must be reported rather than silently corrected.

### 3.3 Cart operations

Customers can request an item to be added to the demonstration cart using a Seller SKU and quantity.

The cart tool:

1. Looks up the SKU in Product Master.
2. Retrieves the authoritative product name, marketplace, price, and status.
3. Validates the requested quantity.
4. Checks the available stock.
5. Calculates the line total.
6. Appends the cart record to the cart Excel workbook.
7. Returns the operation result.

The tool does not reserve or deduct inventory. A successful cart append must not be described as an inventory reservation.

### 3.4 Return and refund support

The Customer Support Specialist can use the available policy tools and RAG knowledge to answer questions about return policies and refund procedures.

For an existing-order return enquiry, the intended workflow is:

1. Retrieve the order.
2. Identify the Seller SKU and order marketplace.
3. Look up the product in Product Master.
4. Identify the product category where available.
5. Retrieve the applicable documented policy.
6. Explain any data mismatch or missing information.

Return periods must be calculated from the **actual delivery date**, not an estimated delivery date. The assistant must not promise that a return or refund will be approved.

### 3.5 Gmail escalation

For unresolved issues requiring human attention, the Customer Support Specialist can use the Gmail escalation tool.

The escalation message can include:

- Customer query
- Marketplace
- Order ID
- Issue description
- Investigation performed
- Reason for escalation
- Recommended next action

The application must confirm that an email was sent only when the Gmail tool returns its explicit success result, `ESCALATION_SUCCESS`.

The project includes a duplicate-prevention log at:

```text
data/escalation_log.json
```

The log is used to prevent the same escalation from being sent repeatedly. If the tool reports a duplicate or an uncertain send outcome, the chatbot must not claim that a new email was sent.

---

## 4. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| User interface | Streamlit | Customer-facing chat interface |
| Backend API | FastAPI | Receives support requests and returns responses |
| API server | Uvicorn | Runs the FastAPI application |
| Agent orchestration | CrewAI | Creates and coordinates AI agents |
| Language model | OpenAI model configured in `.env` | Agent reasoning and response generation |
| Structured data | Excel / XLSX | Demo order, product, and cart records |
| Excel operations | openpyxl | Reads and writes workbook data |
| Knowledge retrieval | RAG | Retrieves documented support information |
| Email integration | Gmail API | Sends human-escalation emails |
| Configuration | python-dotenv | Loads environment variables |
| HTTP communication | requests | Streamlit-to-FastAPI communication |

The exact package versions should be recorded in the project's dependency file after validating the working environment.

---

## 5. System Architecture

The application uses a layered architecture.

```text
                         CUSTOMER
                            |
                            v
                 STREAMLIT CUSTOMER UI
                    GenAI CSK Cart
                            |
                            | HTTP POST
                            v
                     FASTAPI BACKEND
                       app/main.py
                            |
                            v
                 CREWAI SUPPORT WORKFLOW
                       app/crew.py
                            |
                            v
                ECOMMERCE OPERATIONS MANAGER
                   Hierarchical Manager
                      /           \
                     /             \
                    v               v
        ORDER MANAGEMENT       CUSTOMER SUPPORT
           SPECIALIST             SPECIALIST
                |                      |
       ------------------       ---------------------
       |        |       |       |         |         |
       v        v       v       v         v         v
     Orders  Product  Cart     RAG     Policy    Gmail
     Excel   Master   Excel   Knowledge Tools  Escalation
```

### Main application layers

**Frontend — Streamlit**

- Displays the GenAI CSK Cart customer interface.
- Accepts customer questions.
- Maintains session-level conversation history.
- Sends requests to FastAPI.
- Displays assistant responses and errors.

**API — FastAPI**

- Exposes the customer-support endpoint.
- Validates incoming requests.
- Calls the CrewAI support workflow.
- Returns the generated response.

**Orchestration — CrewAI**

- Loads the support knowledge source.
- Creates the manager and specialist agents.
- Delegates tasks according to customer intent.
- Collects specialist findings.
- Produces the consolidated response.

**Business tools and data**

- Excel workbooks provide demonstration order, product, and cart records.
- Policy tools and RAG provide documented support information.
- Gmail integration sends escalation messages.

---

## 6. Multi-Agent Design

The application uses three agents in a hierarchical arrangement.

### 6.1 Ecommerce Operations Manager

**Role:** Central operations manager

**Responsibilities:**

- Understand the latest customer request.
- Identify the type of support required.
- Delegate tasks to the appropriate specialist.
- Coordinate both specialists when a query requires both.
- Review specialist findings.
- Produce one consolidated customer response.
- Avoid unnecessary delegation and repeated questions.

The manager is configured with delegation enabled and acts as the hierarchical manager for the CrewAI process.

### 6.2 Order Management Specialist

**Role:** Ecommerce Order Management Specialist

**Responsibilities:**

- Check order status.
- Retrieve shipment and delivery information.
- Search the order Excel workbook.
- Search Product Master using Seller SKU.
- Identify product information and marketplace discrepancies.
- Add eligible items to the cart workbook.

**Tools assigned:**

- `check_order_status`
- `append_cart_item`
- `lookup_product_master`

The Order Management Specialist does not make return/refund policy decisions and does not send Gmail escalations.

### 6.3 Customer Support Specialist

**Role:** Ecommerce Customer Support Specialist

**Responsibilities:**

- Answer FAQ questions using RAG knowledge.
- Retrieve return policies.
- Retrieve refund information.
- Handle documented support guidance.
- Escalate genuinely unresolved issues through Gmail.

**Tools assigned:**

- `get_return_policy`
- `get_refund_information`
- `send_gmail_escalation`

The Customer Support Specialist does not perform order lookups or cart operations.

### Why separate the agents?

This separation makes responsibilities clearer and reduces the chance of one agent inventing operational information or making decisions outside its assigned role.

---

## 7. Application Workflow

### 7.1 Customer sends a question

A customer enters a question in the Streamlit chat interface.

Example:

```text
Where is my order 1140477567144534?
```

### 7.2 Streamlit sends the request

The frontend sends the customer query to the FastAPI endpoint:

```text
POST /support/chat
```

The request body uses the existing API contract:

```json
{
  "customer_query": "Where is my order 1140477567144534?"
}
```

### 7.3 FastAPI starts the CrewAI workflow

FastAPI calls:

```python
run_customer_support(customer_query)
```

The workflow loads the knowledge source, creates the agents, configures the hierarchical Crew, and starts execution.

### 7.4 Manager delegates to a specialist

For an order enquiry, the manager delegates to the Order Management Specialist.

For a return-policy enquiry, it delegates to the Customer Support Specialist.

For a combined query, it can use both specialists.

### 7.5 Specialist uses the appropriate tool

The specialist retrieves the required business information from the configured tool or knowledge source.

### 7.6 Manager consolidates the result

The manager reviews the specialist findings and returns one customer-facing answer.

### 7.7 Frontend displays the response

FastAPI returns the response to Streamlit, which displays it in the conversation.

---

## 8. Project Folder Structure

The following is the documented project layout. Some generated files, credentials, or optional data files may be created locally during setup.

```text
GenAI CSK Cart/
│
├── .env
├── credentials.json
├── token.json
├── README.md
│
├── app/
│   ├── config.py
│   ├── crew.py
│   ├── main.py
│   │
│   ├── agents/
│   │   └── agents.py
│   │
│   ├── rag/
│   │   └── knowledge.py
│   │
│   └── tools/
│       ├── ecommerce_tools.py
│       └── gmail_tools.py
│
├── data/
│   ├── orders/
│   │   └── ecommerce_orders.xlsx
│   │
│   ├── carts/
│   │   └── cart_items.xlsx
│   │
│   ├── products/
│   │   └── product_master.xlsx
│   │
│   └── escalation_log.json
│
├── ui/
│   └── streamlit_app.py
│
└── scripts/
```

### Important files

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI application and API endpoints |
| `app/crew.py` | CrewAI workflow and manager task |
| `app/agents/agents.py` | Agent definitions, roles, goals, tools, and LLM |
| `app/tools/ecommerce_tools.py` | Order, Product Master, policy, and cart tools |
| `app/tools/gmail_tools.py` | Gmail OAuth and escalation tool |
| `app/rag/knowledge.py` | Loads the ecommerce support knowledge source |
| `app/config.py` | Reads and validates application configuration |
| `ui/streamlit_app.py` | Customer-facing GenAI CSK Cart interface |
| `data/orders/ecommerce_orders.xlsx` | Demonstration order records |
| `data/products/product_master.xlsx` | Product catalog and stock records |
| `data/carts/cart_items.xlsx` | Cart append records |
| `data/escalation_log.json` | Duplicate-escalation tracking |

---

## 9. Prerequisites

Before running the application, prepare:

- Windows 10 or Windows 11
- Python 3.12 recommended for the tested project environment
- pip
- An OpenAI API key and an available model configured for the project
- A Google Cloud project with Gmail API enabled if email escalation is required
- The project's Excel data files
- The project's RAG knowledge documents/source configuration

Check Python:

```cmd
python --version
```

Check pip:

```cmd
python -m pip --version
```

---

## 10. Installation on Windows

The following commands use Windows Command Prompt (CMD).

### Step 1: Open the project folder

```cmd
cd /d "F:\Personal\GenAI Program\WEEK 5 · Buildathon Ecommerce Support Multi-Agent System (CrewAI + Streamlit)"
```

Replace the path with the location of your own project folder.

### Step 2: Create a virtual environment

```cmd
py -3.12 -m venv .venv
```

### Step 3: Activate the environment

```cmd
.venv\Scripts\activate
```

### Step 4: Upgrade pip

```cmd
python -m pip install --upgrade pip
```

### Step 5: Install project dependencies

Install the packages used by the application:

```cmd
pip install crewai fastapi uvicorn streamlit requests openpyxl python-dotenv google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

If the project uses additional RAG or embedding packages, install the exact dependencies used by `app/rag/knowledge.py`.

For reproducible installations, maintain a validated dependency file:

```cmd
pip freeze > requirements.txt
```

After validating the environment, commit `requirements.txt` to the repository.

---

## 11. Environment Configuration

Create a `.env` file in the project root.

Example:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_supported_model_name
ESCALATION_EMAIL_TO=your_support_email@example.com
```

Replace the example values with your own configuration.

### Configuration notes

- `OPENAI_API_KEY` is used to authenticate with the configured OpenAI service.
- `OPENAI_MODEL` identifies the model configured for the CrewAI agents.
- `ESCALATION_EMAIL_TO` identifies the recipient of escalation messages, if this is the variable used by the Gmail tool in your local version.

The application's configuration module should validate required environment variables before starting the agent workflow.

**Never commit your real `.env` file or API keys to GitHub.**

---

## 12. Gmail API Configuration

Gmail escalation requires Google OAuth credentials and an authorized Gmail account.

### Setup overview

1. Open Google Cloud Console.
2. Create or select a Google Cloud project.
3. Enable the Gmail API.
4. Configure the OAuth consent screen as required for your account and testing mode.
5. Create OAuth client credentials for a Desktop application if that matches the application's InstalledAppFlow configuration.
6. Download the OAuth client file.
7. Save it locally as `credentials.json` in the project root, unless your code specifies another path.
8. Run the application and complete the Google authorization flow.
9. The OAuth flow may create `token.json` for subsequent authorization.

### Gmail escalation flow

```text
Customer requests human assistance
              |
              v
Manager identifies escalation intent
              |
              v
Order Agent verifies available order details
              |
              v
Support Agent prepares escalation
              |
              v
Gmail API sends the email
              |
              v
Tool returns success or failure
              |
              v
Manager communicates the actual result
```

### Important

- Use a test Gmail account during development.
- Do not upload `credentials.json` or `token.json` to GitHub.
- Do not expose OAuth tokens in logs or screenshots.
- Confirm an email was sent only when the tool reports success.
- Review the escalation log and Gmail Sent folder when testing duplicate prevention.

---

## 13. Business Data Files

The application uses Excel workbooks as demonstration business data.

### 13.1 Order workbook

File:

```text
data/orders/ecommerce_orders.xlsx
```

The order lookup tool reads the order information available in this workbook.

Typical fields used by the workflow include:

- Order ID
- Marketplace
- Order status
- Courier
- Tracking ID
- Estimated delivery date
- Seller SKU

The actual workbook headers are authoritative. Keep the workbook structure aligned with the lookup code.

### 13.2 Product Master workbook

File:

```text
data/products/product_master.xlsx
```

The Product Master contains product catalog information.

The project data previously used includes fields such as:

```text
Marketplace
Added Date
Seller SKU
Product Name
Category
Brand
Quantity
Unit Price
Status
```

Seller SKU is used as the primary product lookup key.

### 13.3 Cart workbook

File:

```text
data/carts/cart_items.xlsx
```

The cart tool appends successful cart operations.

The cart workbook uses fields such as:

```text
Cart_ID
Marketplace
Added Date
Seller SKU
Product Name
Quantity
Unit Price
Total Price
Status
```

The cart tool calculates the total from the validated product price and requested quantity.

**Inventory note:** Appending a cart record does not reserve or deduct stock from Product Master.

### 13.4 Escalation log

File:

```text
data/escalation_log.json
```

The log stores escalation fingerprints and status information used by the duplicate-prevention workflow.

Do not manually delete or edit this file during normal testing. An uncertain email-send result should be checked against Gmail before any manual recovery.

---

## 14. Running the Application

The application uses two processes: FastAPI and Streamlit.

### Terminal 1: Start FastAPI

Open CMD in the project root, activate the virtual environment, and run:

```cmd
.venv\Scripts\activate
uvicorn app.main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

### Terminal 2: Start Streamlit

Open a second CMD window:

```cmd
cd /d "F:\Personal\GenAI Program\WEEK 5 · Buildathon Ecommerce Support Multi-Agent System (CrewAI + Streamlit)"
.venv\Scripts\activate
streamlit run ui\streamlit_app.py
```

Streamlit normally displays the local application URL in the terminal.

Open that URL in a browser.

### Startup order

Start FastAPI first, then Streamlit. The Streamlit application communicates with the FastAPI backend using the configured local API URL.

---

## 15. Using the Application

The redesigned single-page interface is branded **GenAI CSK Cart**.

The interface includes:

- Brand header
- Ecommerce support welcome banner
- Quick-access support cards
- Track-order prompt
- Product-information prompt
- Returns and refunds prompt
- Human-support prompt
- Interactive chat area
- Conversation history
- Conversation clearing control
- Backend connection status

### Example usage

1. Open GenAI CSK Cart in your browser.
2. Select a quick action or type a question.
3. Wait for the assistant to process the request.
4. Review the response.
5. Ask a follow-up question when required.
6. Clear the conversation when starting a new independent test.

The frontend maintains conversation history in the Streamlit session. This is session-level context, not a persistent customer-account or cross-device conversation database.

---

## 16. Example Customer Questions

### Order management

```text
Where is my order 1140477567144534?
```

```text
Check order status for 261201QP5GD9FU.
```

```text
What is the tracking ID for my order?
```

### Product information

```text
Find product details for SKU 100627003.
```

```text
Is SKU 400627003 available?
```

```text
Check the stock and price for SKU 500627004.
```

### Cart operations

```text
Add 2 units of SKU 100627003 to my cart.
```

```text
Add 1 unit of SKU 400627003 to my cart.
```

```text
Can I add 5 units of SKU 300627002?
```

### Return and refund

```text
What is the return policy for Electronics products?
```

```text
What is the return policy for Fashion products?
```

```text
Can I return an item from my existing order?
```

```text
What is the refund process?
```

### Human escalation

```text
My issue is still unresolved. I need human support.
```

```text
I don't want another AI explanation. Please escalate my issue through Gmail.
```

```text
Please escalate order 1140477567144534 to the human support team.
```

---

## 17. Testing and Validation

Test the application in stages. Record the actual result and verify data changes instead of relying only on the chatbot's text.

| Test area | Example test | Expected validation |
|---|---|---|
| Order lookup | Existing Order ID | Correct order details returned |
| Unknown order | Non-existing Order ID | No fabricated order details |
| Product lookup | Existing Seller SKU | Product Master data returned |
| Unknown SKU | Non-existing Seller SKU | Clear not-found response |
| Marketplace mismatch | Order and Product Master differ | Discrepancy reported |
| Cart success | Valid active SKU and quantity | New cart row created |
| Cart validation | Inactive or insufficient-stock SKU | Operation rejected |
| Return policy | Electronics category | Documented policy retrieved |
| Refund information | Refund-process question | Documented guidance returned |
| Gmail escalation | Explicit human-support request | Actual email sent and tool success returned |
| Duplicate escalation | Repeat same escalation | Duplicate prevention respected |
| Conversation context | Follow-up question | Earlier relevant context used |
| API health | `/health` | Backend health response |
| API unavailable | Stop FastAPI and send a chat | UI displays connection error |

### Suggested test result statuses

- `PASS` — actual result matches expected result.
- `FAIL` — actual result does not match expected result.
- `PARTIAL` — some expected behaviour works, but part is missing.
- `NOT TESTED` — test has not been executed.

### Important validation checks

For cart tests, inspect `cart_items.xlsx`.

For escalation tests, inspect both:

- `data/escalation_log.json`
- The configured Gmail account's Sent folder

For order and product tests, compare the chatbot response with the source Excel records.

---

## 18. Important Business Rules

The system is designed around the following operational rules.

### Order and product accuracy

- Do not invent order status, courier, tracking ID, or delivery dates.
- Use Seller SKU as the Product Master lookup key.
- Keep order marketplace and Product Master marketplace separate.
- Report marketplace mismatches.
- Do not invent product details when an SKU cannot be found.

### Cart accuracy

- Retrieve product name, marketplace, price, and status from Product Master.
- Validate quantity and stock before adding an item.
- Calculate totals from the retrieved unit price.
- Confirm cart success only after the tool confirms the append operation.
- Do not claim that cart append reserves or deducts inventory.

### Return and refund accuracy

- Use documented return/refund policies.
- Use the actual delivery date to calculate a return period.
- Do not use estimated delivery as actual delivery.
- Do not guarantee refund approval.
- Do not invent category-specific or marketplace-specific policy conditions.

### Escalation accuracy

- Explicit human-support requests should be treated as escalation intent.
- Reuse order and issue details already available in the conversation.
- Do not repeatedly ask for information already supplied.
- Call the Gmail tool when escalation is required.
- Confirm email sending only after explicit tool success.
- Respect duplicate-prevention results.
- Never claim that a human has reviewed or contacted the customer without confirmation.

---

## 19. Error Handling and Reliability

The application includes validation and error handling at multiple levels.

### Streamlit layer

The UI handles common API communication failures, including:

- Backend connection errors
- Request timeouts
- HTTP errors
- Invalid response data
- Unexpected exceptions

### FastAPI layer

The API validates customer requests and returns structured responses. The request model enforces a minimum and maximum query length.

### Tool layer

Business tools should return clear success or failure results for invalid SKUs, stock restrictions, missing orders, and Gmail send errors.

### Gmail duplicate prevention

The escalation log helps prevent repeated sends for the same issue. A send attempt with an uncertain outcome should not automatically be retried, because the email may already have been accepted by Gmail.

### Operational note

The duplicate-prevention mechanism should be reviewed before production use. A local JSON log and process-level locking are suitable for a demonstration, but they are not a complete distributed transaction or multi-instance locking solution.

---

## 20. Security and Privacy Considerations

Before publishing the repository:

- Add `.env` to `.gitignore`.
- Add `credentials.json` to `.gitignore`.
- Add `token.json` to `.gitignore`.
- Do not upload customer personal information.
- Do not upload real order records without authorization.
- Use synthetic or anonymized demonstration data.
- Do not expose API keys or OAuth tokens in screenshots or logs.
- Restrict the Gmail escalation recipient to an authorized test or support mailbox.
- Review the data stored in the escalation log before sharing it.
- Do not commit private customer emails or operational attachments.

### Suggested `.gitignore`

```gitignore
# Environment and secrets
.env
.env.*
!.env.example
credentials.json
token.json
*.pem
*.key

# Python
__pycache__/
*.py[cod]
.venv/
venv/

# Streamlit
.streamlit/secrets.toml

# Local logs and generated data
*.log
data/escalation_log.json

# Editor and OS files
.vscode/
.idea/
.DS_Store
Thumbs.db
```

Review this list against your actual project. If your demo workbooks contain private information, exclude them or replace them with sanitized sample workbooks before publishing.

---

## 21. Current Scope and Limitations

This project is a demonstration application. The following boundaries are important:

1. **Excel-based data:** Order, product, and cart operations use local Excel workbooks rather than live marketplace APIs.
2. **Demonstration records:** Results are limited to the records available in the configured workbooks.
3. **No live order synchronization:** The project does not automatically synchronize order changes from Shopee, Lazada, TikTok Shop, Amazon, or another marketplace.
4. **No inventory reservation:** Adding an item to the cart does not reserve or deduct stock.
5. **Session-level chat history:** Conversation history is maintained in the active Streamlit session, not as a full customer account history.
6. **Gmail authorization:** Escalation depends on valid Google OAuth credentials and Gmail API access.
7. **Human follow-up:** Sending an escalation email does not mean a human has already reviewed or resolved the issue.
8. **Agent routing:** CrewAI uses model-based reasoning to select and coordinate agents. Instructions improve routing, but every workflow should be tested.
9. **RAG coverage:** Answers depend on the documents and knowledge sources configured for the RAG loader.
10. **Production readiness:** Authentication, authorization, persistent customer records, concurrency control, monitoring, and production data governance require additional engineering.

---

## 22. Future Enhancements

Potential next steps include:

- Connect real marketplace APIs for live order and product information.
- Add authenticated customer accounts.
- Store conversation history in a persistent database.
- Add order tracking links and shipment timeline visualizations.
- Add human-agent assignment and escalation status tracking.
- Add an operations dashboard for support teams.
- Add structured logs, monitoring, and agent execution tracing.
- Add automated test coverage for tools and API endpoints.
- Add stronger concurrency control for cart and escalation operations.
- Add multilingual support for regional ecommerce customers.
- Add deployment configuration and CI/CD workflows.
- Add role-based access control for internal support users.

These are future possibilities, not claims about the current implementation.

---

## 23. Troubleshooting

### FastAPI does not start

Check the virtual environment and dependencies:

```cmd
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Then run:

```cmd
uvicorn app.main:app --reload
```

Review the terminal output for missing packages or configuration errors.

### Streamlit cannot connect to FastAPI

1. Confirm FastAPI is running.
2. Open `http://127.0.0.1:8000/health`.
3. Check the API base URL in `ui/streamlit_app.py`.
4. Confirm that the backend is listening on the expected port.

### OpenAI authentication error

1. Check the `.env` file.
2. Verify that `OPENAI_API_KEY` is loaded by the configuration module.
3. Verify that `OPENAI_MODEL` is configured correctly.
4. Restart the backend after changing environment variables.
5. Never paste an API key into public logs or GitHub.

### Gmail escalation does not send

1. Verify that the Gmail API is enabled.
2. Verify the OAuth client configuration.
3. Confirm that the authorized account has the required access.
4. Check the configured escalation recipient.
5. Review the FastAPI terminal output.
6. Inspect the Gmail tool result.
7. Check the Sent folder and escalation log before retrying an uncertain send.

### Product SKU is not found

1. Open `data/products/product_master.xlsx`.
2. Confirm the Seller SKU exists.
3. Check the marketplace field.
4. Check the workbook headers against the lookup code.
5. Confirm the application is reading the expected workbook path.

### Cart operation is rejected

Check:

- SKU exists.
- Product is active.
- Quantity is a positive integer.
- Requested quantity does not exceed available stock.
- Product price is valid.
- Product Master data is complete.

### HTTP 422 validation error

Check the FastAPI request schema and the length of the final `customer_query` sent by Streamlit. The complete contextual query, not just the latest message, must remain within the configured maximum length.

---

## 24. Learning Outcomes

Building this project provided practical experience with:

- Designing a multi-agent AI application.
- Creating CrewAI agents with distinct roles and responsibilities.
- Using a hierarchical manager to delegate tasks.
- Integrating custom Python tools with agents.
- Reading and writing Excel data using Python.
- Applying validation to ecommerce cart operations.
- Building a RAG-based customer-support workflow.
- Integrating Gmail using OAuth.
- Exposing AI workflows through FastAPI.
- Building a customer-facing interface with Streamlit.
- Managing conversation context.
- Debugging API validation and agent-routing issues.
- Improving escalation reliability and preventing duplicate actions.
- Separating frontend design from backend application architecture.

The project demonstrates that building an AI application is not only about generating responses. It also requires accurate business data, reliable tool execution, clear agent responsibilities, appropriate error handling, and a usable customer experience.

---

## 25. Contributing

Suggestions and improvements are welcome.

For changes:

1. Fork the repository.
2. Create a feature branch.
3. Make the change.
4. Test the affected workflow.
5. Submit a pull request with a clear description.

When contributing, avoid committing secrets, OAuth tokens, private customer data, or production business records.

---

## 26. License

Choose and add a license before allowing others to reuse, modify, or distribute this project.

If no license file is included, the repository should not be assumed to grant permission for reuse.

---

## Project Summary

**GenAI CSK Cart** is a practical demonstration of how CrewAI, FastAPI, Streamlit, RAG, Excel-based business tools, and Gmail integration can work together to support ecommerce customer-service workflows.

The central idea is simple:

**Use AI agents to understand the request, specialist tools to verify business information, and human escalation when an issue needs further attention.**

Built as a learning and buildathon project.