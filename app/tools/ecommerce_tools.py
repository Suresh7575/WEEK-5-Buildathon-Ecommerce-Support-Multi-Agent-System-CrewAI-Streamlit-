from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pathlib import Path

from openpyxl import load_workbook
from crewai.tools import tool


# Locate the Excel database from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ORDERS_FILE = PROJECT_ROOT / "data" / "orders" / "ecommerce_orders.xlsx"


@tool("Check Ecommerce Order Status")
def check_order_status(order_id: str) -> str:
    """Search the ecommerce Excel database using an Order ID and return its order details."""

    if not ORDERS_FILE.exists():
        return (
            "Order database file was not found. "
            f"Expected location: {ORDERS_FILE}"
        )

    search_order_id = str(order_id).strip()

    try:
        workbook = load_workbook(
            ORDERS_FILE,
            read_only=True,
            data_only=True
        )

        worksheet = workbook.active
        headers = [
            str(cell).strip() if cell is not None else ""
            for cell in next(worksheet.iter_rows(
                min_row=1,
                max_row=1,
                values_only=True
            ))
        ]

        for row in worksheet.iter_rows(
            min_row=2,
            values_only=True
        ):
            row_order_id = str(row[0]).strip() if row[0] is not None else ""

            if row_order_id.casefold() == search_order_id.casefold():
                order_details = dict(zip(headers, row))
                workbook.close()

                return (
                    "Order found in the ecommerce database:\n"
                    + "\n".join(
                        f"{key}: {value if value is not None else 'Not available'}"
                        for key, value in order_details.items()
                    )
                )

        workbook.close()

        return (
            f"Order ID {search_order_id} was not found "
            "in the ecommerce database. Please verify the Order ID."
        )

    except Exception as error:
        return f"Unable to search the order database: {str(error)}"


@tool("Ecommerce Return Policy")
def get_return_policy(category: str) -> str:
    """Provide general demonstration return policy information."""

    policies = {
        "electronics": (
            "Electronics: Return requests should be submitted "
            "within 7 days of delivery, subject to seller policy."
        ),
        "fashion": (
            "Fashion: Return requests should be submitted "
            "within 15 days of delivery, subject to item eligibility."
        ),
        "general": (
            "General products: Return eligibility depends on "
            "the product category, seller policy and marketplace rules."
        )
    }

    return policies.get(
        category.lower().strip(),
        policies["general"]
    )


@tool("Ecommerce Refund Information")
def get_refund_information() -> str:
    """Explain the general ecommerce refund process."""

    return (
        "Refund process:\n"
        "1. Customer submits a return or refund request.\n"
        "2. Seller or marketplace reviews the request.\n"
        "3. Returned item may undergo inspection.\n"
        "4. Approved refunds are processed through the "
        "original payment method or marketplace wallet.\n"
        "5. Actual refund timelines depend on marketplace "
        "and payment provider policies."
    )

# --------------------------------------------------
# ECOMMERCE CART APPEND TOOL
# --------------------------------------------------

CARTS_DIR = PROJECT_ROOT / "data" / "carts"
CART_FILE = CARTS_DIR / "cart_items.xlsx"

CART_HEADERS = [
    "Cart_ID",
    "Marketplace",
    "Added Date",
    "Seller SKU",
    "Product Name",
    "Quantity",
    "Unit Price",
    "Total Price",
    "Status"
]


def initialize_cart_workbook():
    """Create the cart workbook with headers if it does not exist."""

    CARTS_DIR.mkdir(parents=True, exist_ok=True)

    if not CART_FILE.exists():

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Cart Items"

        worksheet.append(CART_HEADERS)

        # Header formatting
        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="4472C4",
                end_color="4472C4",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        # Column widths
        widths = [16, 16, 22, 18, 28, 12, 15, 15, 16]

        for index, width in enumerate(widths, start=1):
            worksheet.column_dimensions[
                worksheet.cell(row=1, column=index).column_letter
            ].width = width

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = "A1:I1"

        workbook.save(CART_FILE)
        workbook.close()


@tool("Append Item to Ecommerce Cart")
def append_cart_item(
    marketplace: str,
    seller_sku: str,
    product_name: str,
    quantity: int,
    unit_price: float
) -> str:
    """Append a new product to the ecommerce cart Excel database."""

    try:

        # Validate inputs
        marketplace = marketplace.strip()
        seller_sku = seller_sku.strip()
        product_name = product_name.strip()

        quantity = int(quantity)
        unit_price = float(unit_price)

        if not marketplace or not seller_sku or not product_name:
            return "Marketplace, Seller SKU and Product Name are required."

        if quantity <= 0:
            return "Quantity must be greater than zero."

        if unit_price < 0:
            return "Unit price cannot be negative."

        # Create workbook if required
        initialize_cart_workbook()

        workbook = load_workbook(CART_FILE)
        worksheet = workbook.active

        # Generate unique Cart ID
        highest_number = 0

        for row in worksheet.iter_rows(
            min_row=2,
            min_col=1,
            max_col=1,
            values_only=True
        ):
            existing_id = row[0]

            if existing_id and str(existing_id).startswith("CART"):
                try:
                    number = int(str(existing_id)[4:])
                    highest_number = max(highest_number, number)
                except ValueError:
                    continue

        cart_id = f"CART{highest_number + 1:04d}"

        total_price = quantity * unit_price

        added_date = datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        )

        # Append new cart item
        worksheet.append([
            cart_id,
            marketplace,
            added_date,
            seller_sku,
            product_name,
            quantity,
            unit_price,
            total_price,
            "Active"
        ])

        workbook.save(CART_FILE)
        workbook.close()

        return (
            "Product successfully added to ecommerce cart.\n"
            f"Cart ID: {cart_id}\n"
            f"Marketplace: {marketplace}\n"
            f"Seller SKU: {seller_sku}\n"
            f"Product Name: {product_name}\n"
            f"Quantity: {quantity}\n"
            f"Unit Price: {unit_price:.2f}\n"
            f"Total Price: {total_price:.2f}\n"
            f"Cart File: {CART_FILE}"
        )

    except Exception as error:
        return f"Unable to append product to cart: {str(error)}"

