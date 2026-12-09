
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

print("\n===== FASTAPI HEALTH TEST =====")

health_response = client.get("/health")

print("Status Code:", health_response.status_code)
print("Response:", health_response.json())

assert health_response.status_code == 200

print("\n===== CREWAI API INTEGRATION TEST =====")

payload = {
    "customer_query": "Please check the status of order ORD1001."
}

response = client.post(
    "/support/chat",
    json=payload
)

print("Status Code:", response.status_code)
print("API Response:")
print(response.json())

assert response.status_code == 200
assert response.json()["status"] == "success"
assert response.json()["response"]

print("\nFastAPI + CrewAI integration test passed.")
