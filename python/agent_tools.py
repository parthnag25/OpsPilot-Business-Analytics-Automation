from analytics_tools import (
    get_executive_kpis,
    get_warehouse_performance,
    get_supplier_delay_risk,
    get_product_stockout_risk,
    get_customer_segment_performance,
    get_issue_candidates
)


AVAILABLE_TOOLS = {
    "get_executive_kpis": get_executive_kpis,
    "get_warehouse_performance": get_warehouse_performance,
    "get_supplier_delay_risk": get_supplier_delay_risk,
    "get_product_stockout_risk": get_product_stockout_risk,
    "get_customer_segment_performance": get_customer_segment_performance,
    "get_issue_candidates": get_issue_candidates
}


TOOL_DESCRIPTIONS = {
    "get_executive_kpis": (
        "Retrieve company-wide operational KPIs, including "
        "fulfillment, shipment delays, stockouts, returns "
        "and shipping costs."
    ),

        "get_warehouse_performance": (
        "Retrieve all warehouse-level operational performance "
        "and shipment delay metrics. "
        "Use this tool to compare warehouses and identify "
        "underperforming locations. "
        "This tool accepts no arguments. "
        "Always call it with an empty arguments object {}. "
        "Do not supply filters, metrics, warehouse IDs "
        "or any other parameters."
    ),

    "get_supplier_delay_risk": (
        "Retrieve downstream shipment delay metrics "
        "associated with supplier-linked products. "
        "These metrics do not establish supplier fault "
        "or actual supplier delivery reliability."
    ),

    "get_product_stockout_risk": (
        "Retrieve product-level inventory stockout risk "
        "metrics and identify products with inventory "
        "availability concerns."
    ),

    "get_customer_segment_performance": (
        "Retrieve operational and commercial performance "
        "metrics across customer segments."
    ),

    "get_issue_candidates": (
        "Retrieve rule-generated operational issue "
        "candidates, including their categories, metrics "
        "and severity classifications. Candidates require "
        "further investigation."
    )
}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    }
    for name, description in TOOL_DESCRIPTIONS.items()
]


def execute_tool(tool_name, arguments=None):

    if tool_name not in AVAILABLE_TOOLS:
        raise ValueError(f"Unauthorized tool: {tool_name}")

    if arguments:
        raise ValueError(
            f"Unexpected arguments for tool: {tool_name}"
        )

    return AVAILABLE_TOOLS[tool_name]()


if __name__ == "__main__":

    print("OpsPilot AI Tool Registry")
    print("-" * 40)

    for tool_name in AVAILABLE_TOOLS:
        print(f"Registered: {tool_name}")

    print(f"\nTotal registered tools: {len(TOOLS)}")