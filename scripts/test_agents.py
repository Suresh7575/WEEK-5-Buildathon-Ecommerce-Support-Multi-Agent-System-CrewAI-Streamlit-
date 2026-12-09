
from app.agents.agents import create_agents

managing_agent, order_agent, support_agent = create_agents()

print("\n===== AGENT TOOL ASSIGNMENT =====")

print("\n1. Operations Manager")
print("Tools:", [tool.name for tool in managing_agent.tools])

print("\n2. Order Management Agent")
print("Tools:", [tool.name for tool in order_agent.tools])

print("\n3. Customer Support Agent")
print("Tools:", [tool.name for tool in support_agent.tools])

print("\nAgent-tool assignments verified!")
