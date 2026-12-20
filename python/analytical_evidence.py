import json

from analytics_tools import (
    get_warehouse_performance,
    get_executive_kpis
)

from analytical_calculations import (
    compare_percentage_metrics
)


def build_warehouse_delay_evidence(
    warehouses,
    executive_kpis
):
    """Build deterministic warehouse delay evidence."""

    if not warehouses:
        raise ValueError("Warehouse data is unavailable.")

    if not executive_kpis:
        raise ValueError("Executive KPI data is unavailable.")

    valid_warehouses = [
        warehouse
        for warehouse in warehouses
        if warehouse["late_shipment_rate_pct"] is not None
    ]

    if not valid_warehouses:
        raise ValueError("No valid warehouse delay rates.")

    if executive_kpis["late_shipment_rate_pct"] is None:
        raise ValueError("Company-wide delay rate is unavailable.")

    ranked_warehouses = sorted(
        valid_warehouses,
        key=lambda warehouse: warehouse["late_shipment_rate_pct"],
        reverse=True
    )

    highest_risk = ranked_warehouses[0]

    company_rate = executive_kpis[
        "late_shipment_rate_pct"
    ]

    comparison = compare_percentage_metrics(
        highest_risk["late_shipment_rate_pct"],
        company_rate
    )

    return {
        "analysis_type": "warehouse_delay_comparison",
        "dataset_type": "synthetic",
        "warehouses_analyzed": len(valid_warehouses),

        "highest_late_shipment_warehouse": {
            "warehouse_id": highest_risk["warehouse_id"],
            "warehouse_name": highest_risk["warehouse_name"],
            "region": highest_risk["region"],
            "state": highest_risk["state"],
            "total_orders": highest_risk["total_orders"],
            "late_shipments": highest_risk["late_shipments"],
            "late_shipment_rate_pct":
                highest_risk["late_shipment_rate_pct"],
            "average_delay_days":
                highest_risk["average_delay_days"],
            "average_shipping_cost":
                highest_risk["average_shipping_cost"],
            "capacity_units": highest_risk["capacity_units"],
            "labor_hours_available":
                highest_risk["labor_hours_available"]
        },

        "company_benchmark": {
            "late_shipment_rate_pct": company_rate,
            "average_delay_days":
                executive_kpis["average_delay_days"]
        },

        "verified_comparison": comparison,

        "top_three_warehouses": [
            {
                "warehouse_id": warehouse["warehouse_id"],
                "warehouse_name": warehouse["warehouse_name"],
                "late_shipment_rate_pct":
                    warehouse["late_shipment_rate_pct"]
            }
            for warehouse in ranked_warehouses[:3]
        ],

        "evidence_sources": [
            "get_warehouse_performance",
            "get_executive_kpis"
        ],

        "calculation_method": "deterministic_python",

        "limitations": [
            "Warehouse order counts represent shipped orders.",
            "Performance differences do not establish causation.",
            "Root causes require further investigation.",
            "All operational data is synthetic."
        ]
    }


if __name__ == "__main__":

    warehouses = get_warehouse_performance()
    executive_kpis = get_executive_kpis()

    evidence = build_warehouse_delay_evidence(
        warehouses,
        executive_kpis
    )

    print("OpsPilot Analytical Evidence")
    print("=" * 60)

    print(
        json.dumps(
            evidence,
            indent=4,
            default=str
        )
    )

    print("\nEVIDENCE GENERATION: SUCCESSFUL")