
import base64
from email.message import EmailMessage

from crewai.tools import tool

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from app.config import (
    ESCALATION_EMAIL_TO,
    GMAIL_CREDENTIALS_FILE,
    GMAIL_TOKEN_FILE,
    GMAIL_SCOPES
)


def get_gmail_service():
    """Authenticate with Google and return the Gmail API service."""

    credentials = None

    # Reuse an existing OAuth token
    if GMAIL_TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(GMAIL_TOKEN_FILE),
            GMAIL_SCOPES
        )

    # Refresh or request authorization when necessary
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if (
        not credentials
        or not credentials.valid
        or not set(GMAIL_SCOPES).issubset(
            set(credentials.scopes or [])
        )
    ):
        if not GMAIL_CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                "Google credentials.json was not found."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(GMAIL_CREDENTIALS_FILE),
            GMAIL_SCOPES
        )

        credentials = flow.run_local_server(
            host="localhost",
            port=8080,
            open_browser=True,
            access_type="offline",
            prompt="consent"
        )

        # Store the token locally
        GMAIL_TOKEN_FILE.write_text(
            credentials.to_json(),
            encoding="utf-8"
        )

    return build(
        "gmail",
        "v1",
        credentials=credentials
    )


@tool("Send Gmail Escalation")
def send_gmail_escalation(
    customer_query: str,
    issue_description: str,
    investigation_performed: str,
    escalation_reason: str,
    recommended_next_action: str,
    marketplace: str = "Not provided",
    order_id: str = "Not provided"
) -> str:
    """
    Send an automatic Gmail escalation when customer support
    cannot resolve an ecommerce issue.

    Include the original customer query, investigation performed,
    escalation reason and recommended next action.
    """

    try:
        if not ESCALATION_EMAIL_TO:
            return "ESCALATION_FAILED: Recipient email is not configured."

        if not customer_query.strip():
            return "ESCALATION_FAILED: Customer query is missing."

        if not issue_description.strip():
            return "ESCALATION_FAILED: Issue description is missing."

        if not escalation_reason.strip():
            return "ESCALATION_FAILED: Escalation reason is missing."

        service = get_gmail_service()

        email_message = EmailMessage()

        email_message["To"] = ESCALATION_EMAIL_TO
        email_message["Subject"] = (
            f"Ecommerce Support Escalation | "
            f"{marketplace} | {order_id}"
        )

        email_message.set_content(
            f"""
ECOMMERCE CUSTOMER SUPPORT ESCALATION

Customer Query:
{customer_query}

Marketplace:
{marketplace}

Order ID:
{order_id}

Issue Description:
{issue_description}

Investigation Performed:
{investigation_performed}

Reason for Escalation:
{escalation_reason}

Recommended Next Action:
{recommended_next_action}

This email was generated automatically by the
AI Ecommerce Customer Support Assistant.
"""
        )

        encoded_message = base64.urlsafe_b64encode(
            email_message.as_bytes()
        ).decode()

        result = service.users().messages().send(
            userId="me",
            body={"raw": encoded_message}
        ).execute()

        return (
            "ESCALATION_SUCCESS: Gmail escalation sent successfully. "
            f"Recipient: {ESCALATION_EMAIL_TO}. "
            f"Message ID: {result.get('id', 'Not available')}."
        )

    except Exception as error:
        return (
            "ESCALATION_FAILED: Gmail escalation could not be sent. "
            f"Reason: {str(error)}"
        )
