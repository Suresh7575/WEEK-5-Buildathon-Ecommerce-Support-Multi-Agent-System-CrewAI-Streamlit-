
import base64
import hashlib
import json
import os
import threading

from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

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


# --------------------------------------------------
# PERSISTENT DUPLICATE PREVENTION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ESCALATION_LOG_FILE = (
    PROJECT_ROOT / "data" / "escalation_log.json"
)

# Prevent simultaneous duplicate submissions within this process.
ESCALATION_LOCK = threading.Lock()


def _generate_escalation_key(
    customer_query,
    issue_description,
    escalation_reason,
    marketplace,
    order_id
):
    """
    Generate a stable fingerprint for the same escalation incident.
    """

    if order_id.strip().lower() not in (
        "",
        "not provided",
        "none",
        "unknown"
    ):
        identity = [
            marketplace.strip().lower(),
            order_id.strip().lower(),
            issue_description.strip().lower(),
            escalation_reason.strip().lower()
        ]
    else:
        identity = [
            marketplace.strip().lower(),
            customer_query.strip().lower(),
            issue_description.strip().lower(),
            escalation_reason.strip().lower()
        ]

    raw_key = "|".join(identity)

    return hashlib.sha256(
        raw_key.encode("utf-8")
    ).hexdigest()


def _load_escalation_log():
    """Load the persistent escalation history."""

    if not ESCALATION_LOG_FILE.exists():
        return {}

    try:
        with open(
            ESCALATION_LOG_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        return data if isinstance(data, dict) else {}

    except (json.JSONDecodeError, OSError):
        raise RuntimeError(
            "Escalation history could not be read. "
            "Sending was blocked to prevent duplicate emails."
        )


def _save_escalation_log(log_data):
    """Save escalation history using an atomic file replacement."""

    ESCALATION_LOG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_file = ESCALATION_LOG_FILE.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            log_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(
        temporary_file,
        ESCALATION_LOG_FILE
    )


def _reserve_escalation(
    escalation_key,
    marketplace,
    order_id
):
    """
    Reserve an escalation before Gmail submission.

    Existing sent, sending or uncertain records are blocked.
    """

    with ESCALATION_LOCK:

        log_data = _load_escalation_log()

        existing = log_data.get(escalation_key)

        if existing:
            return False, existing

        log_data[escalation_key] = {
            "status": "sending",
            "marketplace": marketplace,
            "order_id": order_id,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "message_id": None
        }

        _save_escalation_log(log_data)

        return True, None


def _update_escalation_status(
    escalation_key,
    status,
    message_id=None
):
    """Update the escalation result in the persistent log."""

    with ESCALATION_LOCK:

        log_data = _load_escalation_log()

        if escalation_key not in log_data:
            raise RuntimeError(
                "Escalation history record was not found."
            )

        log_data[escalation_key]["status"] = status
        log_data[escalation_key]["updated_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

        if message_id:
            log_data[escalation_key]["message_id"] = message_id

        _save_escalation_log(log_data)


# --------------------------------------------------
# GMAIL AUTHENTICATION
# --------------------------------------------------

def get_gmail_service():
    """Authenticate with Google and return the Gmail API service."""

    credentials = None

    if GMAIL_TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(GMAIL_TOKEN_FILE),
            GMAIL_SCOPES
        )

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

        GMAIL_TOKEN_FILE.write_text(
            credentials.to_json(),
            encoding="utf-8"
        )

    return build(
        "gmail",
        "v1",
        credentials=credentials
    )


# --------------------------------------------------
# GMAIL ESCALATION TOOL
# --------------------------------------------------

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
    Send an ecommerce support escalation through Gmail.

    Prevents repeated emails for the same escalation incident
    using a persistent local JSON history.

    If an earlier send is already completed, in progress or
    uncertain, another email for the same incident is blocked.
    """

    try:
        # ------------------------------------------
        # VALIDATE INPUT
        # ------------------------------------------

        if not ESCALATION_EMAIL_TO:
            return (
                "ESCALATION_FAILED: "
                "Recipient email is not configured."
            )

        if not customer_query.strip():
            return (
                "ESCALATION_FAILED: "
                "Customer query is missing."
            )

        if not issue_description.strip():
            return (
                "ESCALATION_FAILED: "
                "Issue description is missing."
            )

        if not escalation_reason.strip():
            return (
                "ESCALATION_FAILED: "
                "Escalation reason is missing."
            )

        # ------------------------------------------
        # GENERATE DUPLICATE CHECK KEY
        # ------------------------------------------

        escalation_key = _generate_escalation_key(
            customer_query=customer_query,
            issue_description=issue_description,
            escalation_reason=escalation_reason,
            marketplace=marketplace,
            order_id=order_id
        )

        # ------------------------------------------
        # PREPARE GMAIL SERVICE
        # ------------------------------------------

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

        # ------------------------------------------
        # RESERVE BEFORE SENDING
        # ------------------------------------------

        reserved, existing = _reserve_escalation(
            escalation_key=escalation_key,
            marketplace=marketplace,
            order_id=order_id
        )

        if not reserved:

            existing_status = existing.get(
                "status",
                "unknown"
            )

            return (
                "ESCALATION_DUPLICATE_BLOCKED: "
                "This escalation has already been submitted "
                "or is awaiting confirmation. "
                f"Existing status: {existing_status}. "
                "No additional email was sent."
            )

        # ------------------------------------------
        # SEND EMAIL
        # ------------------------------------------

        try:
            result = service.users().messages().send(
                userId="me",
                body={"raw": encoded_message}
            ).execute()

            message_id = result.get("id")

            if not message_id:
                _update_escalation_status(
                    escalation_key,
                    "unknown"
                )

                return (
                    "ESCALATION_UNCONFIRMED: Gmail returned "
                    "no message ID. The record is blocked "
                    "from automatic resubmission."
                )

            _update_escalation_status(
                escalation_key=escalation_key,
                status="sent",
                message_id=message_id
            )

            return (
                "ESCALATION_SUCCESS: Gmail escalation sent successfully. "
                f"Recipient: {ESCALATION_EMAIL_TO}. "
                f"Message ID: {message_id}."
            )

        except Exception as send_error:

            # The request may have reached Gmail even if the
            # response was lost. Block automatic resubmission.
            try:
                _update_escalation_status(
                    escalation_key,
                    "unknown"
                )
            except Exception:
                pass

            return (
                "ESCALATION_UNCONFIRMED: Gmail did not provide "
                "a confirmed send response. The outcome may be "
                "uncertain, so this escalation is blocked from "
                "automatic resubmission. "
                f"Reason: {str(send_error)}"
            )

    except Exception as error:

        return (
            "ESCALATION_FAILED: Gmail escalation could not be prepared. "
            f"Reason: {str(error)}"
        )
