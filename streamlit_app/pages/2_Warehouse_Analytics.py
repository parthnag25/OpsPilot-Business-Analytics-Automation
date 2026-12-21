import pandas as pd
import streamlit as st
import plotly.express as px

from utils.data_loader import (
    load_warehouse_performance,
    load_executive_kpis
)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Warehouse Analytics | OpsPilot",
    page_icon="🏭",
    layout="wide"
)

st.title("Warehouse Analytics")

st.caption(
    "Warehouse performance, shipment reliability, "
    "shipping costs and operational resources"
)

st.info(
    "Data source: PostgreSQL | Synthetic operational dataset"
)

# =====================================================
# DATA LOADING
# =====================================================

if st.sidebar.button("Refresh Data"):
    load_warehouse_performance.clear()
    load_executive_kpis.clear()
    st.rerun()

try:
    df = load_warehouse_performance().copy()
    executive_kpis = load_executive_kpis()

except Exception:
    st.error(
        "Unable to retrieve warehouse data. "
        "Verify your PostgreSQL connection."
    )
    st.stop()

if df.empty or not executive_kpis:
    st.warning("Warehouse performance data is unavailable.")
    st.stop()

numeric_columns = [
    "total_orders",
    "total_revenue",
    "late_shipments",
    "late_shipment_rate_pct",
    "average_delay_days",
    "average_shipping_cost",
    "capacity_units",
    "labor_hours_available"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column])

company_benchmark = float(
    executive_kpis["late_shipment_rate_pct"]
)

company_shipping_cost = float(
    executive_kpis["shipping_cost_per_order"]
)

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.divider()
st.sidebar.header("Warehouse Filters")

regions = sorted(df["region"].unique().tolist())

# Region filter
all_regions = st.sidebar.checkbox(
    "All Regions",
    value=True
)

if all_regions:
    selected_regions = regions
else:
    selected_regions = st.sidebar.multiselect(
        "Select Regions",
        options=regions,
        default=[]
    )

region_df = df[
    df["region"].isin(selected_regions)
].copy()

# Warehouse filter
warehouse_options = sorted(
    region_df["warehouse_name"].unique().tolist()
)

all_warehouses = st.sidebar.checkbox(
    "All Warehouses",
    value=True
)

if all_warehouses:
    selected_warehouses = warehouse_options
else:
    selected_warehouses = st.sidebar.multiselect(
        "Select Warehouses",
        options=warehouse_options,
        default=[]
    )

filtered_df = region_df[
    region_df["warehouse_name"].isin(
        selected_warehouses
    )
].copy()

# Handle empty selections
if filtered_df.empty:
    st.warning(
        "No warehouses match the selected filters. "
        "Please select at least one region and warehouse."
    )
    st.stop()

st.caption(
    f"Showing {len(filtered_df)} of {len(df)} warehouses "
    f"across {filtered_df['region'].nunique()} regions."
)

# =====================================================
# WEIGHTED KPI CALCULATIONS
# =====================================================

total_shipments = filtered_df["total_orders"].sum()

total_late_shipments = filtered_df[
    "late_shipments"
].sum()

late_shipment_rate = (
    total_late_shipments / total_shipments * 100
    if total_shipments > 0 else 0
)

average_shipping_cost = (
    (
        filtered_df["average_shipping_cost"]
        * filtered_df["total_orders"]
    ).sum() / total_shipments
    if total_shipments > 0 else 0
)

average_delay = (
    (
        filtered_df["average_delay_days"]
        * filtered_df["total_orders"]
    ).sum() / total_shipments
    if total_shipments > 0 else 0
)

benchmark_gap = (
    late_shipment_rate - company_benchmark
)

shipping_cost_gap = (
    average_shipping_cost - company_shipping_cost
)

# =====================================================
# KPI CARDS
# =====================================================

st.divider()
st.subheader("Warehouse Performance Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Selected Warehouses",
    f"{len(filtered_df)}"
)

col2.metric(
    "Shipped Orders",
    f"{total_shipments:,}"
)

col3.metric(
    "Late Shipments",
    f"{total_late_shipments:,}"
)

col4, col5, col6 = st.columns(3)

rounded_benchmark_gap = round(float(benchmark_gap), 2)
rounded_shipping_gap = round(float(shipping_cost_gap), 2)

col4.metric(
    "Late Shipment Rate",
    f"{late_shipment_rate:.2f}%",
    delta=(
        "0.00 pp vs company"
        if rounded_benchmark_gap == 0
        else f"{rounded_benchmark_gap:+.2f} pp vs company"
    ),
    delta_color=(
        "off" if rounded_benchmark_gap == 0 else "inverse"
    )
)

col5.metric(
    "Average Shipping Cost",
    f"${average_shipping_cost:.2f}",
    delta=(
        "$0.00 vs company"
        if rounded_shipping_gap == 0
        else f"{rounded_shipping_gap:+.2f} USD vs company"
    ),
    delta_color=(
        "off" if rounded_shipping_gap == 0 else "inverse"
    )
)

col6.metric(
    "Average Shipment Delay",
    f"{average_delay:.2f} days"
)

st.caption(
    "Shipment rates are calculated from shipment counts. "
    "Average shipping costs and delays are estimated "
    "using shipment-weighted warehouse averages."
)

# =====================================================
# CHART STYLING
# =====================================================

def style_chart(fig, height=450):

    fig.update_layout(
        height=height,
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        legend_title_text="",
        margin=dict(
            l=20,
            r=60,
            t=60,
            b=30
        )
    )

    return fig


# =====================================================
# SHIPMENT PERFORMANCE BENCHMARK
# =====================================================

st.divider()
st.subheader("Late Shipment Performance")

performance_df = filtered_df.sort_values(
    "late_shipment_rate_pct",
    ascending=True
).copy()

performance_df["Performance"] = (
    performance_df["late_shipment_rate_pct"]
    .apply(
        lambda rate: "Above Benchmark"
        if rate > company_benchmark
        else "At or Below Benchmark"
    )
)

fig = px.bar(
    performance_df,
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
    x=company_benchmark,
    line_dash="dash",
    line_color="#F59E0B",
    annotation_text=(
        f"Company: {company_benchmark:.2f}%"
    ),
    annotation_position="top left"
)

fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

fig = style_chart(fig, height=500)

fig.update_layout(
    legend=dict(
        orientation="h",
        y=1.15,
        x=0
    ),
    margin=dict(l=20, r=60, t=100, b=30),
    xaxis=dict(
        range=[
            0,
            max(
                company_benchmark,
                performance_df[
                    "late_shipment_rate_pct"
                ].max()
            ) * 1.25
        ]
    ),
    yaxis_title=None
)

st.plotly_chart(fig, width="stretch")

# =====================================================
# SHIPPING COST ANALYSIS
# =====================================================

st.divider()
st.subheader("Shipping Cost and Shipment Volume")

left, right = st.columns(2)

with left:

    st.markdown("#### Average Shipping Cost")

    cost_df = filtered_df.sort_values(
        "average_shipping_cost"
    )

    fig_cost = px.bar(
        cost_df,
        x="average_shipping_cost",
        y="warehouse_name",
        orientation="h",
        text="average_shipping_cost",
        color_discrete_sequence=["#3B82F6"],
        labels={
            "average_shipping_cost": "Cost per Shipped Order ($)",
            "warehouse_name": "Warehouse"
        }
    )

    fig_cost.add_vline(
        x=company_shipping_cost,
        line_dash="dash",
        line_color="#F59E0B",
        annotation_text=(
            f"Company: ${company_shipping_cost:.2f}"
        ),
        annotation_position="top left"
    )

    fig_cost.update_traces(
        texttemplate="$%{text:.2f}",
        textposition="outside",
        cliponaxis=False
    )

    fig_cost = style_chart(fig_cost)

    fig_cost.update_layout(
        yaxis_title=None,
        xaxis=dict(
            range=[
                0,
                max(
                    company_shipping_cost,
                    cost_df["average_shipping_cost"].max()
                ) * 1.25
            ]
        )
    )

    st.plotly_chart(
        fig_cost,
        width="stretch"
    )

with right:

    st.markdown("#### Shipment Volume vs Late Shipment Rate")

    fig_scatter = px.scatter(
        filtered_df,
        x="total_orders",
        y="late_shipment_rate_pct",
        color="region",
        size="late_shipments",
        hover_name="warehouse_name",
        hover_data=[
            "average_delay_days",
            "average_shipping_cost"
        ],
        labels={
            "total_orders": "Shipped Orders",
            "late_shipment_rate_pct": "Late Shipment Rate (%)",
            "region": "Region",
            "late_shipments": "Late Shipments"
        }
    )

    fig_scatter.add_hline(
        y=company_benchmark,
        line_dash="dash",
        line_color="#F59E0B"
    )

    fig_scatter = style_chart(fig_scatter)

    st.plotly_chart(
        fig_scatter,
        width="stretch"
    )

# =====================================================
# RESOURCE ANALYSIS
# =====================================================

st.divider()
st.subheader("Warehouse Resource Profile")

resource_left, resource_right = st.columns(2)

with resource_left:

    st.markdown("#### Warehouse Capacity")

    fig_capacity = px.bar(
        filtered_df.sort_values("capacity_units"),
        x="capacity_units",
        y="warehouse_name",
        orientation="h",
        color_discrete_sequence=["#8B5CF6"],
        labels={
            "capacity_units": "Capacity Units",
            "warehouse_name": "Warehouse"
        }
    )

    fig_capacity = style_chart(fig_capacity)

    fig_capacity.update_layout(
        yaxis_title=None
    )

    st.plotly_chart(
        fig_capacity,
        width="stretch"
    )

with resource_right:

    st.markdown("#### Available Labor Hours")

    fig_labor = px.bar(
        filtered_df.sort_values(
            "labor_hours_available"
        ),
        x="labor_hours_available",
        y="warehouse_name",
        orientation="h",
        color_discrete_sequence=["#06B6D4"],
        labels={
            "labor_hours_available": "Available Labor Hours",
            "warehouse_name": "Warehouse"
        }
    )

    fig_labor = style_chart(fig_labor)

    fig_labor.update_layout(
        yaxis_title=None
    )

    st.plotly_chart(
        fig_labor,
        width="stretch"
    )

st.caption(
    "Capacity and labor availability are descriptive "
    "resource indicators. They do not establish actual "
    "utilization, productivity or causes of shipment delays."
)

# =====================================================
# DYNAMIC BUSINESS INSIGHTS
# =====================================================

st.divider()
st.subheader("Operational Insights")

highest_delay = filtered_df.sort_values(
    "late_shipment_rate_pct",
    ascending=False
).iloc[0]

lowest_delay = filtered_df.sort_values(
    "late_shipment_rate_pct",
    ascending=True
).iloc[0]

highest_cost = filtered_df.sort_values(
    "average_shipping_cost",
    ascending=False
).iloc[0]

above_benchmark = filtered_df[
    filtered_df["late_shipment_rate_pct"]
    > company_benchmark
]

highest_gap = (
    highest_delay["late_shipment_rate_pct"]
    - company_benchmark
)

st.info(
    f"{highest_delay['warehouse_name']} has the highest "
    f"late shipment rate in the selected group at "
    f"{highest_delay['late_shipment_rate_pct']:.2f}%. "
    f"Its company benchmark gap is "
    f"{highest_gap:+.2f} percentage points."
)

st.success(
    f"{lowest_delay['warehouse_name']} has the lowest "
    f"late shipment rate in the selected group at "
    f"{lowest_delay['late_shipment_rate_pct']:.2f}%."
)

st.info(
    f"{highest_cost['warehouse_name']} has the highest "
    f"average shipping cost in the selected group at "
    f"${highest_cost['average_shipping_cost']:.2f} "
    f"per shipped order."
)

st.write(
    f"**{len(above_benchmark)} of "
    f"{len(filtered_df)} selected warehouses** "
    f"exceed the company late shipment benchmark."
)

st.caption(
    "Insights are generated through deterministic "
    "calculations, not an LLM."
)

# =====================================================
# DETAILED WAREHOUSE TABLE
# =====================================================

st.divider()
st.subheader("Detailed Warehouse Performance")

display_df = filtered_df.copy()

display_df["benchmark_gap_pp"] = (
    display_df["late_shipment_rate_pct"]
    - company_benchmark
)

display_df = display_df.rename(
    columns={
        "warehouse_id": "Warehouse ID",
        "warehouse_name": "Warehouse",
        "region": "Region",
        "state": "State",
        "total_orders": "Shipped Orders",
        "total_revenue": "Order Value ($)",
        "late_shipments": "Late Shipments",
        "late_shipment_rate_pct": "Late Shipment Rate (%)",
        "average_delay_days": "Average Delay (Days)",
        "average_shipping_cost": "Average Shipping Cost ($)",
        "capacity_units": "Capacity Units",
        "labor_hours_available": "Available Labor Hours",
        "benchmark_gap_pp": "Benchmark Gap (pp)"
    }
)

display_df = display_df.sort_values(
    "Late Shipment Rate (%)",
    ascending=False
).round(2)

st.dataframe(
    display_df,
    width="stretch",
    hide_index=True,
    column_config={
        "Shipped Orders": st.column_config.NumberColumn(
            format="localized"
        ),
        "Order Value ($)": st.column_config.NumberColumn(
            format="$%.2f"
        ),
        "Late Shipments": st.column_config.NumberColumn(
            format="localized"
        ),
        "Late Shipment Rate (%)": st.column_config.NumberColumn(
            format="%.2f%%"
        ),
        "Average Delay (Days)": st.column_config.NumberColumn(
            format="%.2f days"
        ),
        "Average Shipping Cost ($)": st.column_config.NumberColumn(
            format="$%.2f"
        ),
        "Capacity Units": st.column_config.NumberColumn(
            format="localized"
        ),
        "Available Labor Hours": st.column_config.NumberColumn(
            format="localized"
        ),
        "Benchmark Gap (pp)": st.column_config.NumberColumn(
            format="%+.2f pp"
        )
    }
)

# =====================================================
# CSV EXPORT
# =====================================================

csv_data = display_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Warehouse Performance CSV",
    data=csv_data,
    file_name="opspilot_warehouse_performance.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "OpsPilot | Warehouse Intelligence | "
    "Read-only PostgreSQL Analytics"
)