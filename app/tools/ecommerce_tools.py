
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

from crewai.tools import tool


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ORDERS_FILE = (
    PROJECT_ROOT / "data" / "orders" / "ecommerce_orders.xlsx"
)

PRODUCT_MASTER_FILE = (
    PROJECT_ROOT / "data" / "products" / "product_master.xlsx"
)

CARTS_DIR = PROJECT_ROOT / "data" / "carts"

CART_FILE = CARTS_DIR / "cart_items.xlsx"


# ==================================================
# COMMON PRODUCT MASTER LOOKUP
# ==================================================

def _find_product_in_master(
    seller_sku: str,
    marketplace: str = ""
):
    """
    Internal helper.

    Retrieve authoritative product information from Product Master.

    Returns:
        (product_dict, None) on success
        (None, error_message) on failure
    """

    if not PRODUCT_MASTER_FILE.exists():
        return None, (
            "Product Master database was not found. "
            f"Expected location: {PRODUCT_MASTER_FILE}"
        )

    search_sku = str(seller_sku).strip()
    search_marketplace = str(marketplace).strip()

    if not search_sku:
        return None, "Seller SKU is required."

    workbook = None

    try:
        workbook = load_workbook(
            PRODUCT_MASTER_FILE,
            read_only=True,
            data_only=True
        )

        worksheet = workbook.active

        rows = worksheet.iter_rows(values_only=True)

        headers = next(rows, None)

        if not headers:
            return None, "Product Master workbook is empty."

        header_map = {
            str(header).strip().casefold(): index
            for index, header in enumerate(headers)
            if header is not None
        }

        required_columns = [
            "seller sku",
            "product name",
            "category",
            "brand",
            "marketplace",
            "quantity",
            "unit price",
            "status"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in header_map
        ]

        if missing_columns:
            return None, (
                "Product Master is missing required columns: "
                + ", ".join(missing_columns)
            )

        sku_index = header_map["seller sku"]

        matching_products = []

        for row in rows:

            if sku_index >= len(row):
                continue

            row_sku = (
                str(row[sku_index]).strip()
                if row[sku_index] is not None
                else ""
            )

            if row_sku.casefold() != search_sku.casefold():
                continue

            product = {}

            for column in required_columns:

                index = header_map[column]

                product[column] = (
                    row[index]
                    if index < len(row) and row[index] is not None
                    else None
                )

            matching_products.append(product)

        if not matching_products:
            return None, (
                f"Seller SKU {search_sku} was not found "
                "in Product Master."
            )

        # If marketplace is supplied, find the exact marketplace record.
        if search_marketplace:

            matching_products = [
                product
                for product in matching_products
                if str(
                    product["marketplace"] or ""
                ).strip().casefold()
                == search_marketplace.casefold()
            ]

            if not matching_products:
                available_marketplaces = ", ".join(
                    sorted({
                        str(product["marketplace"])
                        for product in [
                            product for product in matching_products
                        ]
                        if product["marketplace"]
                    })
                )

                return None, (
                    f"Marketplace mismatch for SKU {search_sku}. "
                    f"Requested marketplace: {search_marketplace}. "
                    "The requested marketplace record was not found. "
                    "Please verify the Seller SKU and marketplace."
                )

        # Do not arbitrarily select a record if SKU is duplicated.
        if len(matching_products) > 1:
            return None, (
                f"Multiple Product Master records were found "
                f"for SKU {search_sku}. Please specify the marketplace."
            )

        return matching_products[0], None

    except Exception as error:

        return None, (
            f"Unable to search Product Master: {str(error)}"
        )

    finally:

        if workbook is not None:
            workbook.close()


# ==================================================
# ORDER STATUS LOOKUP TOOL
# ==================================================

@tool("Check Ecommerce Order Status")
def check_order_status(order_id: str) -> str:
    """Search the ecommerce Excel database using an Order ID and return its order details."""

    if not ORDERS_FILE.exists():
        return (
            "Order database file was not found. "
            f"Expected location: {ORDERS_FILE}"
        )

    search_order_id = str(order_id).strip()

    if not search_order_id:
        return "Order ID is required."

    workbook = None

    try:

        workbook = load_workbook(
            ORDERS_FILE,
            read_only=True,
            data_only=True
        )

        worksheet = workbook.active

        headers = [
            str(cell).strip() if cell is not None else ""
            for cell in next(
                worksheet.iter_rows(
                    min_row=1,
                    max_row=1,
                    values_only=True
                )
            )
        ]

        for row in worksheet.iter_rows(
            min_row=2,
            values_only=True
        ):

            row_order_id = (
                str(row[0]).strip()
                if row[0] is not None
                else ""
            )

            if row_order_id.casefold() == search_order_id.casefold():

                order_details = dict(zip(headers, row))

                return (
                    "Order found in the ecommerce database:\n"
                    + "\n".join(
                        f"{key}: "
                        f"{value if value is not None else 'Not available'}"
                        for key, value in order_details.items()
                    )
                )

        return (
            f"Order ID {search_order_id} was not found "
            "in the ecommerce database. Please verify the Order ID."
        )

    except Exception as error:

        return (
            f"Unable to search the order database: {str(error)}"
        )

    finally:

        if workbook is not None:
            workbook.close()


# ==================================================
# PRODUCT MASTER LOOKUP TOOL
# ==================================================

@tool("Lookup Product Master")
def lookup_product_master(
    seller_sku: str,
    marketplace: str = ""
) -> str:
    """
    Search Product Master using Seller SKU.

    Return product name, category, brand, marketplace,
    stock quantity, unit price and product status.

    Optionally validate the marketplace.
    """

    product, error = _find_product_in_master(
        seller_sku=seller_sku,
        marketplace=marketplace
    )

    if error:
        return error

    return (
        "Product found in Product Master:\n"
        f"Seller SKU: {seller_sku}\n"
        f"Product Name: {product['product name']}\n"
        f"Category: {product['category']}\n"
        f"Brand: {product['brand']}\n"
        f"Product Master Marketplace: {product['marketplace']}\n"
        f"Stock Quantity: {product['quantity']}\n"
        f"Unit Price: {product['unit price']}\n"
        f"Product Status: {product['status']}\n"
        "Note: Product Master marketplace is kept separate "
        "from the order marketplace. "
        "Stock availability does not determine return eligibility."
    )


# ==================================================
# RETURN POLICY TOOL
# ==================================================

@tool("Ecommerce Return Policy")
def get_return_policy(category: str) -> str:
    """Provide general demonstration return policy information."""

    policies = {
        "electronics": (
            "Electronics: Return requests should be submitted "
            "within 7 days of actual delivery, subject to seller policy."
        ),

        "fashion": (
            "Fashion: Return requests should be submitted "
            "within 15 days of actual delivery, subject to item eligibility."
        ),

        "general": (
            "General products: Return eligibility depends on "
            "the product category, seller policy and marketplace rules."
        )
    }

    return policies.get(
        str(category).lower().strip(),
        policies["general"]
    )


# ==================================================
# REFUND INFORMATION TOOL
# ==================================================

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


# ==================================================
# CART WORKBOOK INITIALIZATION
# ==================================================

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

    CARTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if not CART_FILE.exists():

        workbook = Workbook()

        worksheet = workbook.active
        worksheet.title = "Cart Items"

        worksheet.append(CART_HEADERS)

        for cell in worksheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                start_color="4472C4",
                end_color="4472C4",
                fill_type="solid"
            )

            cell.alignment = Alignment(
                horizontal="center"
            )

        widths = [
            16, 16, 22, 18, 28,
            12, 15, 15, 16
        ]

        for index, width in enumerate(widths, start=1):

            column_letter = worksheet.cell(
                row=1,
                column=index
            ).column_letter

            worksheet.column_dimensions[
                column_letter
            ].width = width

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = "A1:I1"

        workbook.save(CART_FILE)
        workbook.close()


# ==================================================
# ECOMMERCE CART APPEND TOOL
# ==================================================

@tool("Append Item to Ecommerce Cart")
def append_cart_item(
    seller_sku: str,
    quantity: int,
    marketplace: str = ""
) -> str:
    """
    Add a product to the ecommerce cart using Seller SKU.

    IMPORTANT:
    - Retrieve product name from Product Master.
    - Retrieve marketplace from Product Master.
    - Retrieve unit price from Product Master.
    - Validate product status.
    - Validate available stock.
    - Calculate total price automatically.
    - Never accept product name or price invented by the AI agent.

    Marketplace is optional. If supplied, it must match
    the Product Master marketplace.
    """

    workbook = None

    try:

        # ------------------------------------------
        # 1. Validate input
        # ------------------------------------------

        seller_sku = str(seller_sku).strip()

        if not seller_sku:
            return "Seller SKU is required."

        try:

            quantity = int(quantity)

        except (ValueError, TypeError):

            return "Quantity must be a valid whole number."

        if quantity <= 0:
            return "Quantity must be greater than zero."

        # ------------------------------------------
        # 2. Retrieve authoritative product details
        # ------------------------------------------

        product, error = _find_product_in_master(
            seller_sku=seller_sku,
            marketplace=marketplace
        )

        if error:
            return (
                "Cart operation rejected.\n"
                f"Reason: {error}"
            )

        # ------------------------------------------
        # 3. Retrieve product details from Excel
        # ------------------------------------------

        product_name = str(
            product["product name"]
        ).strip()

        product_marketplace = str(
            product["marketplace"]
        ).strip()

        product_status = str(
            product["status"]
        ).strip()

        try:

            stock_quantity = int(
                float(product["quantity"])
            )

            unit_price = float(
                product["unit price"]
            )

        except (ValueError, TypeError):

            return (
                "Cart operation rejected. "
                "Product stock or unit price is invalid "
                "in Product Master."
            )

        # ------------------------------------------
        # 4. Validate product information
        # ------------------------------------------

        if not product_name:
            return "Cart operation rejected. Product name is missing."

        if not product_marketplace:
            return "Cart operation rejected. Marketplace is missing."

        if product_status.casefold() != "active":

            return (
                "Cart operation rejected.\n"
                f"Product: {product_name}\n"
                f"Status: {product_status}\n"
                "Only active products can be added to the cart."
            )

        if stock_quantity <= 0:

            return (
                "Cart operation rejected.\n"
                f"Product: {product_name}\n"
                "Available stock: 0\n"
                "This product is currently out of stock."
            )

        if quantity > stock_quantity:

            return (
                "Cart operation rejected.\n"
                f"Product: {product_name}\n"
                f"Available stock: {stock_quantity}\n"
                f"Requested quantity: {quantity}\n"
                "Requested quantity exceeds available stock."
            )

        if unit_price < 0:

            return (
                "Cart operation rejected. "
                "Product price cannot be negative."
            )

        # ------------------------------------------
        # 5. Calculate price
        # ------------------------------------------

        total_price = round(
            quantity * unit_price,
            2
        )

        # ------------------------------------------
        # 6. Initialize cart workbook
        # ------------------------------------------

        initialize_cart_workbook()

        workbook = load_workbook(CART_FILE)

        worksheet = workbook.active

        # ------------------------------------------
        # 7. Validate existing cart headers
        # ------------------------------------------

        existing_headers = [
            str(cell.value).strip()
            if cell.value is not None
            else ""
            for cell in worksheet[1]
        ]

        if existing_headers != CART_HEADERS:

            return (
                "Cart operation rejected. "
                "The existing cart Excel columns do not "
                "match the expected structure. "
                "Please verify the workbook before appending."
            )

        # ------------------------------------------
        # 8. Generate next Cart ID
        # ------------------------------------------

        highest_number = 0

        for row in worksheet.iter_rows(
            min_row=2,
            min_col=1,
            max_col=1,
            values_only=True
        ):

            existing_id = row[0]

            if (
                existing_id
                and str(existing_id).startswith("CART")
            ):

                try:

                    number = int(
                        str(existing_id)[4:]
                    )

                    highest_number = max(
                        highest_number,
                        number
                    )

                except ValueError:
                    continue

        cart_id = (
            f"CART{highest_number + 1:04d}"
        )

        # ------------------------------------------
        # 9. Append product to Excel
        # ------------------------------------------

        added_date = datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        )

        worksheet.append([
            cart_id,
            product_marketplace,
            added_date,
            seller_sku,
            product_name,
            quantity,
            unit_price,
            total_price,
            "Active"
        ])

        # Save workbook before confirming success.
        workbook.save(CART_FILE)

        return (
            "Product successfully added to ecommerce cart.\n"
            f"Cart ID: {cart_id}\n"
            f"Marketplace: {product_marketplace}\n"
            f"Seller SKU: {seller_sku}\n"
            f"Product Name: {product_name}\n"
            f"Quantity: {quantity}\n"
            f"Available Stock: {stock_quantity}\n"
            f"Unit Price: {unit_price:.2f}\n"
            f"Total Price: {total_price:.2f}\n"
            f"Product Status: {product_status}\n"
            f"Cart File: {CART_FILE}"
        )

    except Exception as error:

        return (
            f"Unable to append product to cart: {str(error)}"
        )

    finally:

        if workbook is not None:
            workbook.close()
