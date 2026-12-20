from pprint import pprint

from database_connector import get_connection


def execute_query(query):
    """Execute an internal analytical query."""

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_executive_kpis():
    """Retrieve executive operational KPIs."""

    results = execute_query("""
        SELECT *
        FROM opspilot.vw_executive_kpi_summary;
    """)

    return results[0] if results else None


def get_warehouse_performance():
    """Retrieve warehouse performance metrics."""

    return execute_query("""
        SELECT *
        FROM opspilot.vw_warehouse_performance;
    """)


def get_supplier_delay_risk():
    """Retrieve supplier-associated shipment delay metrics."""

    return execute_query("""
        SELECT *
        FROM opspilot.vw_supplier_delay_risk;
    """)


def get_product_stockout_risk():
    """Retrieve product-level inventory stockout metrics."""

    return execute_query("""
        SELECT *
        FROM opspilot.vw_product_stockout_risk;
    """)


def get_customer_segment_performance():
    """Retrieve customer segment performance."""

    return execute_query("""
        SELECT *
        FROM opspilot.vw_customer_segment_performance;
    """)


def get_issue_candidates():
    """Retrieve potential operational issues."""

    return execute_query("""
        SELECT *
        FROM opspilot.vw_ai_issue_candidates;
    """)


if __name__ == "__main__":

    print("\nOPSPILOT - ANALYTICAL TOOLS TEST")
    print("=" * 60)

    print("\n1. EXECUTIVE KPIs")
    pprint(get_executive_kpis(), sort_dicts=False)

    print("\n2. WAREHOUSE PERFORMANCE")
    print("Records:", len(get_warehouse_performance()))

    print("\n3. SUPPLIER DELAY RISK")
    print("Records:", len(get_supplier_delay_risk()))

    print("\n4. PRODUCT STOCKOUT RISK")
    print("Records:", len(get_product_stockout_risk()))

    print("\n5. CUSTOMER SEGMENT PERFORMANCE")
    print("Records:", len(get_customer_segment_performance()))

    print("\n6. OPERATIONAL ISSUE CANDIDATES")
    print("Records:", len(get_issue_candidates()))

    print("\nALL ANALYTICAL TOOLS EXECUTED SUCCESSFULLY")