
from app.crew import run_customer_support

print("\n======================================")
print(" ECOMMERCE MULTI-AGENT + RAG TEST")
print("======================================")

customer_query = (
    "Please add 1 Laptop Stand to my Shopee cart. "
    "Seller SKU: 600627005. Unit price: 899."
)

print("\nCustomer Query:", customer_query)
print("\nStarting multi-agent RAG workflow...\n")

result = run_customer_support(customer_query)

print("\n======================================")
print(" FINAL CUSTOMER SUPPORT RESPONSE")
print("======================================")

print(result.raw)

print("\n======================================")
print(" MULTI-AGENT RAG TEST COMPLETED")
print("======================================")
