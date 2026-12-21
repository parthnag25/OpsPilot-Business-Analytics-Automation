import streamlit as st
import plotly.express as px

from utils.data_loader import (
    load_executive_kpis,
    load_warehouse_performance
)

st.set_page_config(
    page_title="Executive Overview | OpsPilot",
    page_icon="📊",
    layout="wide"
)

# Page header
st.title("Executive Overview")
st.caption(
    "Company-wide operational performance and supply chain intelligence"
)

st.info("Data source: PostgreSQL | Synthetic operational dataset")

# Refresh controls
if st.sidebar.button("Refresh Data"):
    load_executive_kpis.clear()
    load_warehouse_performance.clear()
    st.rerun()

# Retrieve database metrics
try:
    kpis = load_executive_kpis()
    warehouses = load_warehouse_performance()

except Exception:
    st.error(
        "Unable to retrieve operational data. "
        "Verify your PostgreSQL connection."
    )
    st.stop()

if not kpis or warehouses.empty:
    st.warning("Operational data is unavailable.")
    st.stop()

st.divider()

# Executive KPI cards
st.subheader("Key Performance Indicators")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Orders",
    f"{kpis['total_orders']:,}"
)

col2.metric(
    "Total Order Value",
    f"${kpis['total_revenue']:,.2f}"
)

col3.metric(
    "Order Fulfillment Rate",
    f"{kpis['order_fulfillment_rate_pct']:.2f}%"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "On-Time Delivery",
    f"{kpis['on_time_delivery_rate_pct']:.2f}%"
)

col5.metric(
    "Late Shipment Rate",
    f"{kpis['late_shipment_rate_pct']:.2f}%"
)

col6.metric(
    "Inventory Stockout Rate",
    f"{kpis['stockout_rate_pct']:.2f}%"
)

col7, col8, col9 = st.columns(3)

col7.metric(
    "Return Rate",
    f"{kpis['return_rate_pct']:.2f}%"
)

col8.metric(
    "Shipping Cost per Shipped Order",
    f"${kpis['shipping_cost_per_order']:.2f}"
)

col9.metric(
    "Average Shipment Delay",
    f"{kpis['average_delay_days']:.2f} days"
)

st.caption(
    "Order value is not recognized accounting revenue. "
    "Stockout rate represents flagged inventory records."
)

st.divider()

# Warehouse performance
st.subheader("Warehouse Performance Benchmark")

warehouse_chart = warehouses.copy()

warehouse_chart["late_shipment_rate_pct"] = (
    warehouse_chart["late_shipment_rate_pct"].astype(float)
)

warehouse_chart = warehouse_chart.sort_values(
    "late_shipment_rate_pct",
    ascending=True
)

benchmark = float(kpis["late_shipment_rate_pct"])

warehouse_chart["Performance"] = (
    warehouse_chart["late_shipment_rate_pct"]
    .apply(
        lambda rate: "Above Benchmark"
        if rate > benchmark
        else "At or Below Benchmark"
    )
)

fig = px.bar(
    warehouse_chart,
    x="late_shipment_rate_pct",
    y="warehouse_name",
    orientation="h",
    color="Performance",
    text="late_shipment_rate_pct",
    color_discrete_map={
        "Above Benchmark": "#EF4444",
        "At or Below Benchmark": "#10B981"
    },
    labels={
        "late_shipment_rate_pct": "Late Shipment Rate (%)",
        "warehouse_name": "Warehouse"
    }
)

fig.add_vline(
    x=benchmark,
    line_dash="dash",
    line_color="#F59E0B",
    annotation_text=f"Company: {benchmark:.2f}%",
    annotation_position="top right"
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    height=550,
    template="plotly_dark",
    paper_bgcolor="#0B1120",
    plot_bgcolor="#0B1120",
    legend_title_text="",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.12,
        xanchor="left",
        x=0
    ),
    margin=dict(l=20, r=60, t=100, b=30),
    xaxis=dict(
        range=[
            0,
            warehouse_chart["late_shipment_rate_pct"].max() * 1.20
        ]
    ),
    yaxis_title=None
)

st.plotly_chart(fig, width="stretch")

# Warehouse summary
highest_risk = warehouse_chart.iloc[-1]

gap = (
    highest_risk["late_shipment_rate_pct"] - benchmark
)

st.warning(
    f"{highest_risk['warehouse_name']} has the highest "
    f"late shipment rate at "
    f"{highest_risk['late_shipment_rate_pct']:.2f}%, "
    f"representing a gap of {gap:+.2f} percentage points "
    f"against the company benchmark."
)

st.divider()

st.caption(
    "OpsPilot | Executive Intelligence | "
    "Read-only PostgreSQL Analytics"
)