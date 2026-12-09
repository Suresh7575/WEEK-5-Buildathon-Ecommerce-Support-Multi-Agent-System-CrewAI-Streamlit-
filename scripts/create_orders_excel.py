
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

PROJECT_ROOT = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "orders"
    / "ecommerce_orders.xlsx"
)

# Create workbook
workbook = Workbook()
sheet = workbook.active
sheet.title = "Orders"

# Excel column headers
headers = [
    "Order_ID",
    "Marketplace",
    "Ordered Date",
    "Seller SKU",
    "Status",
    "Payment Method",
    "Courier Name",
    "Tracking_ID",
    "Estimated_Delivery"
]

sheet.append(headers)

# Actual ecommerce order records supplied by the user
orders = [
    ["261201QP5GD9FU", "Shopee", "2026-12-03 15:06", "100627003", "Shipped", "QR PromptPay", "SPX Express", "TH262725454348F", "08-12-2026 15:06"],
    ["261201QYS2ASFF", "Shopee", "2026-12-03 16:11", "101159423", "Processing", "Credit Card/Debit Card", "SPX Express", "TH261933060924B", "08-12-2026 16:11"],
    ["587505277379183634", "Tiktok", "2026-12-03 16:21", "101299627", "Shipped", "PromptPay", "J&T Express", "JTTH209868079186", "08-12-2026 16:21"],
    ["261202S5UH8D1C", "Shopee", "2026-12-03 16:30", "101322381x2", "Delivered", "QR PromptPay", "SPX Express", "TH264210867950T", "08-12-2026 16:30"],
    ["587529271642195201", "Tiktok", "2026-12-03 18:14", "101322381", "Processing", "PayLater + TikTok Shop Balance", "J&T Express", "JTTH210181519903", "08-12-2026 18:14"],
    ["261203UC2P6XPS", "Shopee", "2026-12-03 2:58", "101288207+101288420", "Shipped", "ShopeePay Balance", "SPX Express", "TH263217777801P", "08-12-2026 02:58"],
    ["1140452372264787", "Lazada", "2026-12-03 12:48", "101241779", "Shipped", "VIRTUAL_ACCOUNT_DEEPLINK_KBANK", "Pickup: LEX TH, Delivery: LEX TH", "LEXPU0726105705", "08-12-2026 12:48"],
    ["1140477567144534", "Lazada", "2026-12-03 14:00", "101322381", "Processing", "COD", "Pickup: LEX TH, Delivery: LEX TH", "LEXPU0726118066", "08-12-2026 14:00"],
    ["261203VJW13ASE", "Shopee", "2026-12-03 14:32", "101289420", "Delivered", "SPayLater", "SPX Express", "TH266411677819I", "08-12-2026 14:32"],
    ["587545332647953425", "Tiktok", "2026-12-03 15:01", "101243667", "Delivered", "COD", "J&T Express", "JTTH210467533500", "08-12-2026 15:01"],
    ["261203VMSAC8EB", "Shopee", "2026-12-01 15:48", "100986959", "Delivered", "ShopeePay Linked Bank Account", "SPX Express", "TH260869036137Z", "06-12-2026 15:48"],
    ["1132047601964083", "Lazada", "2026-12-01 18:40", "101205029x3", "Delivered", "COD", "Pickup: LEX TH, Delivery: Flash TH TAP", "TH33049E8SN36B", "06-12-2026 18:40"],
    ["1132022464013433", "Lazada", "2026-12-01 19:22", "100208441", "Delivered", "COD", "Pickup: LEX TH, Delivery: LEX TH", "LEXPU0726130966", "06-12-2026 19:22"],
    ["1132017063555588", "Lazada", "2026-12-02 6:01", "100848435", "Delivered", "COD", "Pickup: LEX TH, Delivery: Kerry", "KEXLM1008390967", "07-12-2026 06:01"],
    ["587548678417975196", "Tiktok", "2026-12-02 20:23", "101271036", "Delivered", "PayLater", "J&T Express", "JTTH210734934502", "07-12-2026 20:23"]
]

# Add records
for order in orders:
    sheet.append(order)

# Format header
for cell in sheet[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(
        start_color="1F4E78",
        end_color="1F4E78",
        fill_type="solid"
    )
    cell.alignment = Alignment(horizontal="center")

# Set column widths
column_widths = {
    "A": 24,
    "B": 15,
    "C": 22,
    "D": 22,
    "E": 16,
    "F": 38,
    "G": 42,
    "H": 25,
    "I": 24
}

for column, width in column_widths.items():
    sheet.column_dimensions[column].width = width

# Enable filter and freeze header
sheet.auto_filter.ref = sheet.dimensions
sheet.freeze_panes = "A2"

# Save workbook
workbook.save(OUTPUT_FILE)

print("====================================")
print("ECOMMERCE ORDER DATABASE CREATED")
print("====================================")
print("File:", OUTPUT_FILE)
print("Total orders:", len(orders))
print("Total columns:", len(headers))
print("Marketplaces: Shopee, Tiktok, Lazada")
print("====================================")
