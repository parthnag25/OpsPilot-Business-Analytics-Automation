import json
import time

from ollama import Client
from analytics_tools import get_executive_kpis

client = Client(host="http://127.0.0.1:11434")

MODEL = "qwen3:8b"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_executive_kpis",
            "description": (
                "Retrieve company-wide operational KPIs "
                "from the OpsPilot PostgreSQL database, "
                "including fulfillment rate, late shipment "
                "rate, stockout rate, and return rate."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

AVAILABLE_TOOLS = {
    "get_executive_kpis": get_executive_kpis
}


def test_tool_calling():

    start_time = time.perf_counter()

    messages = [
        {
            "role": "system",
            "content": (
                "You are OpsPilot, a supply chain business analyst. "
                "Use the available tools to retrieve actual business data. "
                "Never invent numerical metrics. "
                "Clearly distinguish facts from assumptions."
            )
        },
        {
            "role": "user",
            "content": (
                "What is our company-wide late shipment rate "
                "and inventory stockout rate?"
            )
        }
    ]

    response = client.chat(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        think=False
    )

    messages.append(response.message)

    if not response.message.tool_calls:
        print("TEST FAILED: No tool was selected.")
        print(response.message.content)
        return

    for tool_call in response.message.tool_calls:

        tool_name = tool_call.function.name

        print(f"\nTool selected: {tool_name}")

        if tool_name not in AVAILABLE_TOOLS:
            raise ValueError(f"Unauthorized tool: {tool_name}")

        result = AVAILABLE_TOOLS[tool_name]()

        result_json = json.dumps(
            result,
            default=str,
            indent=2
        )

        print("\nDatabase response:")
        print(result_json)

        messages.append({
            "role": "tool",
            "tool_name": tool_name,
            "content": result_json
        })

    final_response = client.chat(
        model=MODEL,
        messages=messages,
        think=False
    )

    elapsed_time = time.perf_counter() - start_time

    print("\nAI-generated business response:")
    print(final_response.message.content)

    print(f"\nTotal response time: {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    test_tool_calling()