
from app.tools.ecommerce_tools import (
    check_order_status,
    get_return_policy,
    get_refund_information
)

tools = [
    check_order_status,
    get_return_policy,
    get_refund_information
]

print("\n===== ECOMMERCE TOOLS VERIFICATION =====")

for index, ecommerce_tool in enumerate(tools, start=1):
    print(f"{index}. {ecommerce_tool.name}")
    print(f"   Description: {ecommerce_tool.description}")

print("\nAll ecommerce tools imported successfully!")
