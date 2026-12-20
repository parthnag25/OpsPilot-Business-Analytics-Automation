from database_connector import get_connection


def test_permissions():

    query = """
        SELECT
            current_user AS database_user,
            current_setting('transaction_read_only') AS read_only,
            has_schema_privilege(
                current_user, 'opspilot', 'CREATE'
            ) AS can_create_objects,
            has_table_privilege(
                current_user, 'opspilot.fact_orders', 'SELECT'
            ) AS can_read_raw_orders,
            has_table_privilege(
                current_user, 'opspilot.fact_orders', 'INSERT'
            ) AS can_insert,
            has_table_privilege(
                current_user, 'opspilot.fact_orders', 'UPDATE'
            ) AS can_update,
            has_table_privilege(
                current_user, 'opspilot.fact_orders', 'DELETE'
            ) AS can_delete;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchone()

    print("\nOPSPILOT - DATABASE SECURITY TEST")
    print("=" * 50)

    for key, value in results.items():
        print(f"{key}: {value}")

    restricted_permissions = [
        "can_create_objects",
        "can_read_raw_orders",
        "can_insert",
        "can_update",
        "can_delete"
    ]

    passed = (
        results["database_user"] == "opspilot_reader"
        and results["read_only"] == "on"
        and not any(results[key] for key in restricted_permissions)
    )

    if passed:
        print("\nSECURITY CHECK: PASSED")
    else:
        print("\nSECURITY CHECK: FAILED")
        raise SystemExit(1)


if __name__ == "__main__":
    test_permissions()