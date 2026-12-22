import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    load_supplier_risk,
    load_executive_kpis
)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Supplier Analytics | OpsPilot",
    page_icon="🚚",
    layout="wide"
)

st.title("Supplier Analytics")

st.caption(
    "Analyze supplier-associated shipment delays, "
    "operational exposure and supplier risk indicators."
)

st.info(
    "This dashboard uses synthetic operational data "
    "from the OpsPilot PostgreSQL database."
)

# =====================================================
# DATA LOADING
# =====================================================

st.sidebar.header("Data Controls")

if st.sidebar.button("Refresh Data"):
    load_supplier_risk.clear()
    load_executive_kpis.clear()
    st.rerun()

try:
    df = load_supplier_risk().copy()
    executive_kpis = load_executive_kpis()

except Exception as error:
    st.error(f"Unable to load supplier data: {error}")
    st.stop()

if df.empty or not executive_kpis:
    st.warning(
        "Supplier or executive KPI data is unavailable."
    )
    st.stop()

numeric_columns = [
    "standard_lead_time_days",
    "supplier_risk_score",
    "total_orders",
    "delayed_orders",
    "supplier_delay_rate_pct",
    "avg_delay_days",
    "total_shipping_cost"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="raise"
    )

if (
    (df["total_orders"] <= 0).any()
    or (df["delayed_orders"] < 0).any()
    or (
        df["delayed_orders"] > df["total_orders"]
    ).any()
):
    st.error("Invalid supplier order counts detected.")
    st.stop()

company_delay_rate = float(
    executive_kpis["late_shipment_rate_pct"]
)

company_shipping_cost = float(
    executive_kpis["shipping_cost_per_order"]
)

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.divider()
st.sidebar.header("Supplier Filters")

regions = sorted(
    df["supplier_region"].unique().tolist()
)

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
    df["supplier_region"].isin(selected_regions)
].copy()

supplier_options = sorted(
    region_df["supplier_name"].unique().tolist(),
    key=lambda name: int(name.split()[-1])
)

all_suppliers = st.sidebar.checkbox(
    "All Suppliers",
    value=True
)

if all_suppliers:
    selected_suppliers = supplier_options
else:
    selected_suppliers = st.sidebar.multiselect(
        "Select Suppliers",
        options=supplier_options,
        default=[]
    )

filtered_df = region_df[
    region_df["supplier_name"].isin(
        selected_suppliers
    )
].copy()

if filtered_df.empty:
    st.warning(
        "No suppliers match the selected filters. "
        "Please select at least one region and supplier."
    )
    st.stop()

st.caption(
    f"Showing {len(filtered_df)} of {len(df)} suppliers "
    f"across "
    f"{filtered_df['supplier_region'].nunique()} regions."
)

# =====================================================
# WEIGHTED KPI CALCULATIONS
# =====================================================

total_suppliers = len(filtered_df)

total_orders = int(
    filtered_df["total_orders"].sum()
)

total_delayed_orders = int(
    filtered_df["delayed_orders"].sum()
)

total_shipping_cost = float(
    filtered_df["total_shipping_cost"].sum()
)

delay_rate = (
    total_delayed_orders / total_orders * 100
)

average_shipping_cost = (
    total_shipping_cost / total_orders
)

average_delay_days = (
    filtered_df["avg_delay_days"]
    * filtered_df["total_orders"]
).sum() / total_orders

benchmark_gap = round(
    delay_rate - company_delay_rate,
    2
)

shipping_cost_gap = round(
    average_shipping_cost - company_shipping_cost,
    2
)

filtered_df["supplier_delay_rate_pct"] = (
    filtered_df["delayed_orders"]
    / filtered_df["total_orders"]
    * 100
).round(2)

filtered_df["average_shipping_cost"] = (
    filtered_df["total_shipping_cost"]
    / filtered_df["total_orders"]
)

filtered_df["benchmark_gap_pp"] = (
    filtered_df["supplier_delay_rate_pct"]
    - company_delay_rate
)

highest_delay_supplier = filtered_df.sort_values(
    "supplier_delay_rate_pct",
    ascending=False
).iloc[0]

lowest_delay_supplier = filtered_df.sort_values(
    "supplier_delay_rate_pct",
    ascending=True
).iloc[0]

highest_volume_supplier = filtered_df.sort_values(
    "delayed_orders",
    ascending=False
).iloc[0]

highest_risk_supplier = filtered_df.sort_values(
    "supplier_risk_score",
    ascending=False
).iloc[0]

above_benchmark = int(
    (
        filtered_df["supplier_delay_rate_pct"]
        > company_delay_rate
    ).sum()
)

# =====================================================
# KPI CARDS
# =====================================================

st.subheader("Supplier Performance Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Selected Suppliers",
    f"{total_suppliers:,}"
)

col2.metric(
    "Supplier-Linked Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Delayed Orders",
    f"{total_delayed_orders:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Associated Delay Rate",
    f"{delay_rate:.2f}%",
    delta=(
        "0.00 pp vs company"
        if benchmark_gap == 0
        else f"{benchmark_gap:+.2f} pp vs company"
    ),
    delta_color=(
        "off" if benchmark_gap == 0 else "inverse"
    )
)

col5.metric(
    "Average Shipping Cost",
    f"${average_shipping_cost:.2f}",
    delta=(
        "$0.00 vs company"
        if shipping_cost_gap == 0
        else f"{shipping_cost_gap:+.2f} USD vs company"
    ),
    delta_color=(
        "off" if shipping_cost_gap == 0 else "inverse"
    )
)

col6.metric(
    "Highest Associated Delay Rate",
    str(highest_delay_supplier["supplier_name"])
)

col6.caption(
    f"Delay rate: "
    f"{highest_delay_supplier['supplier_delay_rate_pct']:.2f}%"
)

st.caption(
    f"Company late shipment benchmark: "
    f"{company_delay_rate:.2f}% | "
    f"Company average shipping cost: "
    f"${company_shipping_cost:.2f}"
)

st.divider()

# =====================================================
# COLOR CONFIGURATION
# =====================================================

risk_colors = {
    "Above Benchmark": "#EF4444",
    "At or Below Benchmark": "#3B82F6"
}

region_colors = {
    "Midwest": "#3B82F6",
    "Northeast": "#8B5CF6",
    "South": "#14B8A6",
    "West": "#F59E0B"
}

filtered_df["risk_status"] = (
    filtered_df["supplier_delay_rate_pct"].apply(
        lambda rate: (
            "Above Benchmark"
            if rate > company_delay_rate
            else "At or Below Benchmark"
        )
    )
)

# =====================================================
# REGIONAL AGGREGATION
# =====================================================

region_summary = (
    filtered_df.groupby(
        "supplier_region",
        as_index=False
    )
    .agg(
        supplier_count=("supplier_id", "nunique"),
        total_orders=("total_orders", "sum"),
        delayed_orders=("delayed_orders", "sum"),
        total_shipping_cost=("total_shipping_cost", "sum")
    )
)

region_summary["delay_rate_pct"] = (
    region_summary["delayed_orders"]
    / region_summary["total_orders"]
    * 100
).round(2)

region_summary["benchmark_gap_pp"] = (
    region_summary["delay_rate_pct"]
    - company_delay_rate
)

region_summary["risk_status"] = (
    region_summary["delay_rate_pct"].apply(
        lambda rate: (
            "Above Benchmark"
            if rate > company_delay_rate
            else "At or Below Benchmark"
        )
    )
)

# =====================================================
# SUPPLIER DELAY RATE RANKING
# =====================================================

st.subheader("Supplier-Associated Delay Rate Ranking")

ranking_chart = px.bar(
    filtered_df.sort_values(
        "supplier_delay_rate_pct",
        ascending=True
    ),
    x="supplier_delay_rate_pct",
    y="supplier_name",
    orientation="h",
    color="risk_status",
    color_discrete_map=risk_colors,
    text="supplier_delay_rate_pct",
    labels={
        "supplier_delay_rate_pct": "Associated Delay Rate (%)",
        "supplier_name": "Supplier",
        "risk_status": "Benchmark Status"
    },
    hover_data={
        "supplier_region": True,
        "total_orders": ":,",
        "delayed_orders": ":,",
        "benchmark_gap_pp": ":.2f"
    }
)

ranking_chart.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

ranking_chart.update_yaxes(
    categoryorder="array",
    categoryarray=filtered_df.sort_values(
        "supplier_delay_rate_pct",
        ascending=True
    )["supplier_name"].tolist()
)

ranking_chart.add_vline(
    x=company_delay_rate,
    line_dash="dash",
    line_color="#FBBF24",
    annotation_text=(
        f"Company: {company_delay_rate:.2f}%"
    ),
    annotation_position="top left"
)

ranking_chart.update_layout(
    height=max(400, len(filtered_df) * 30),
    legend=dict(
        orientation="h",
        y=1.10,
        x=0
    ),
    margin=dict(t=75, r=65)
)

ranking_chart.update_xaxes(
    range=[
        0,
        max(
            float(
                filtered_df[
                    "supplier_delay_rate_pct"
                ].max()
            ),
            company_delay_rate
        ) * 1.25
    ]
)

st.plotly_chart(
    ranking_chart,
    width="stretch"
)

st.caption(
    "Delay rates reflect downstream shipment outcomes "
    "associated with supplier-linked products."
)

st.divider()

# =====================================================
# REGIONAL DELAY PERFORMANCE
# =====================================================

st.subheader("Regional Delay Performance")

regional_chart = px.bar(
    region_summary.sort_values(
        "delay_rate_pct",
        ascending=False
    ),
    x="supplier_region",
    y="delay_rate_pct",
    color="risk_status",
    color_discrete_map=risk_colors,
    text="delay_rate_pct",
    labels={
        "supplier_region": "Supplier Region",
        "delay_rate_pct": "Associated Delay Rate (%)",
        "risk_status": "Benchmark Status"
    },
    hover_data={
        "supplier_count": True,
        "total_orders": ":,",
        "delayed_orders": ":,",
        "benchmark_gap_pp": ":.2f"
    }
)

regional_chart.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

regional_chart.add_hline(
    y=company_delay_rate,
    line_dash="dash",
    line_color="#FBBF24",
    annotation_text=(
        f"Company: {company_delay_rate:.2f}%"
    )
)

regional_chart.update_layout(
    height=430,
    legend=dict(
        orientation="h",
        y=1.15,
        x=0
    ),
    margin=dict(t=75, b=60)
)

regional_chart.update_yaxes(
    range=[
        0,
        max(
            float(
                region_summary["delay_rate_pct"].max()
            ),
            company_delay_rate
        ) * 1.25
    ]
)

st.plotly_chart(
    regional_chart,
    width="stretch"
)

st.divider()

# =====================================================
# DELAY CONTRIBUTION AND VOLUME ANALYSIS
# =====================================================

left_col, right_col = st.columns(2)

with left_col:

    st.subheader("Regional Delayed Order Contribution")

    if total_delayed_orders > 0:

        contribution_chart = px.pie(
            region_summary,
            names="supplier_region",
            values="delayed_orders",
            color="supplier_region",
            color_discrete_map=region_colors,
            hole=0.55
        )

        contribution_chart.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "%{label}<br>"
                "Delayed Orders: %{value:,}<br>"
                "Contribution: %{percent}"
                "<extra></extra>"
            )
        )

        contribution_chart.update_layout(
            height=430,
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

        st.plotly_chart(
            contribution_chart,
            width="stretch"
        )

    else:
        st.info(
            "No delayed orders in the selected suppliers."
        )

    st.caption(
        "Regional contribution to delayed order counts "
        "within the current selection."
    )

with right_col:

    st.subheader("Order Volume vs Delay Rate")

    volume_chart = px.scatter(
        filtered_df,
        x="total_orders",
        y="supplier_delay_rate_pct",
        color="supplier_region",
        color_discrete_map=region_colors,
        size="delayed_orders",
        hover_name="supplier_name",
        size_max=45,
        labels={
            "total_orders": "Supplier-Linked Orders",
            "supplier_delay_rate_pct": "Associated Delay Rate (%)",
            "supplier_region": "Supplier Region",
            "delayed_orders": "Delayed Orders"
        },
        hover_data={
            "supplier_delay_rate_pct": ":.2f",
            "total_orders": ":,",
            "delayed_orders": ":,"
        }
    )

    volume_chart.add_hline(
        y=company_delay_rate,
        line_dash="dash",
        line_color="#FBBF24"
    )

    volume_chart.update_layout(
        height=430,
        legend=dict(
            orientation="h",
            y=-0.15
        )
    )

    st.plotly_chart(
        volume_chart,
        width="stretch"
    )

    st.caption(
        "Bubble size represents delayed order volume."
    )

st.divider()

# =====================================================
# SUPPLIER RISK SCORE ANALYSIS
# =====================================================

st.subheader("Supplier Risk Score vs Observed Delay Rate")

risk_chart = px.scatter(
    filtered_df,
    x="supplier_risk_score",
    y="supplier_delay_rate_pct",
    color="supplier_region",
    color_discrete_map=region_colors,
    size="total_orders",
    size_max=45,
    hover_name="supplier_name",
    labels={
        "supplier_risk_score": "Recorded Supplier Risk Score",
        "supplier_delay_rate_pct": "Associated Delay Rate (%)",
        "supplier_region": "Supplier Region",
        "total_orders": "Supplier-Linked Orders"
    },
    hover_data={
        "supplier_delay_rate_pct": ":.2f",
        "standard_lead_time_days": True,
        "delayed_orders": ":,"
    }
)

risk_chart.add_hline(
    y=company_delay_rate,
    line_dash="dash",
    line_color="#FBBF24",
    annotation_text=(
        f"Company: {company_delay_rate:.2f}%"
    )
)

risk_chart.update_layout(
    height=450,
    legend=dict(
        orientation="h",
        y=1.12,
        x=0
    )
)

risk_chart.update_xaxes(dtick=1)

st.plotly_chart(
    risk_chart,
    width="stretch"
)

st.caption(
    "Risk scores are recorded source attributes. "
    "Their scoring methodology has not been verified. "
    "The chart does not establish causation or "
    "validate the predictive accuracy of the scores."
)

st.divider()

# =====================================================
# STANDARD LEAD TIME ANALYSIS
# =====================================================

st.subheader("Standard Lead Time by Supplier")

lead_time_chart = px.bar(
    filtered_df.sort_values(
        "standard_lead_time_days",
        ascending=False
    ),
    x="supplier_name",
    y="standard_lead_time_days",
    color="supplier_region",
    color_discrete_map=region_colors,
    text="standard_lead_time_days",
    labels={
        "supplier_name": "Supplier",
        "standard_lead_time_days": "Standard Lead Time (Days)",
        "supplier_region": "Supplier Region"
    },
    hover_data={
        "supplier_risk_score": True,
        "supplier_delay_rate_pct": ":.2f"
    }
)

lead_time_chart.update_traces(
    textposition="outside",
    cliponaxis=False
)

lead_time_chart.update_xaxes(
    tickangle=-45,
    categoryorder="array",
    categoryarray=filtered_df.sort_values(
        "standard_lead_time_days",
        ascending=False
    )["supplier_name"].tolist()
)

lead_time_chart.update_yaxes(
    range=[
        0,
        float(
            filtered_df[
                "standard_lead_time_days"
            ].max()
        ) * 1.25
    ]
)

lead_time_chart.update_layout(
    height=450,
    legend=dict(
        orientation="h",
        y=1.12,
        x=0
    ),
    margin=dict(t=75, b=100)
)

st.plotly_chart(
    lead_time_chart,
    width="stretch"
)

st.caption(
    "Standard lead time is a reference attribute, "
    "not an observed supplier delivery duration."
)

st.divider()

# =====================================================
# OPERATIONAL INSIGHTS
# =====================================================

st.subheader("Operational Insights")

if benchmark_gap > 0:

    st.warning(
        f"The selected suppliers have an associated "
        f"delay rate of {delay_rate:.2f}%, which is "
        f"{benchmark_gap:.2f} percentage points above "
        f"the company benchmark."
    )

elif benchmark_gap < 0:

    st.success(
        f"The selected suppliers have an associated "
        f"delay rate of {delay_rate:.2f}%, which is "
        f"{abs(benchmark_gap):.2f} percentage points "
        f"below the company benchmark."
    )

else:

    st.info(
        "The selected supplier-associated delay rate "
        "is aligned with the company benchmark "
        "to two decimal places."
    )

insight_col1, insight_col2, insight_col3 = st.columns(3)

with insight_col1:

    st.markdown("#### Highest Delay Rate")

    st.write(
        f"**{highest_delay_supplier['supplier_name']}**"
    )

    st.write(
        f"Region: "
        f"{highest_delay_supplier['supplier_region']}"
    )

    st.write(
        f"Associated delay rate: "
        f"**{highest_delay_supplier['supplier_delay_rate_pct']:.2f}%**"
    )

    st.write(
        f"Delayed orders: "
        f"**{int(highest_delay_supplier['delayed_orders']):,}**"
    )

with insight_col2:

    st.markdown("#### Lowest Delay Rate")

    st.write(
        f"**{lowest_delay_supplier['supplier_name']}**"
    )

    st.write(
        f"Region: "
        f"{lowest_delay_supplier['supplier_region']}"
    )

    st.write(
        f"Associated delay rate: "
        f"**{lowest_delay_supplier['supplier_delay_rate_pct']:.2f}%**"
    )

    st.write(
        f"Delayed orders: "
        f"**{int(lowest_delay_supplier['delayed_orders']):,}**"
    )

with insight_col3:

    st.markdown("#### Highest Recorded Risk Score")

    st.write(
        f"**{highest_risk_supplier['supplier_name']}**"
    )

    st.write(
        f"Risk score: "
        f"**{int(highest_risk_supplier['supplier_risk_score'])}**"
    )

    st.write(
        f"Associated delay rate: "
        f"**{highest_risk_supplier['supplier_delay_rate_pct']:.2f}%**"
    )

st.info(
    f"{above_benchmark} of {total_suppliers} selected "
    f"suppliers have associated delay rates above "
    f"the company benchmark."
)

st.markdown("#### Additional Operational Metrics")

metric_col1, metric_col2 = st.columns(2)

metric_col1.metric(
    "Total Associated Shipping Cost",
    f"${total_shipping_cost:,.2f}"
)

metric_col2.metric(
    "Weighted Average Delay",
    f"{average_delay_days:.2f} days"
)

st.markdown("#### Recommended Investigation Priorities")

st.write(
    f"- Review **{highest_delay_supplier['supplier_name']}** "
    f"for its highest observed associated delay rate "
    f"within the selected suppliers."
)

st.write(
    f"- Prioritize volume-based investigation of "
    f"**{highest_volume_supplier['supplier_name']}**, "
    f"which accounts for "
    f"**{int(highest_volume_supplier['delayed_orders']):,}** "
    f"delayed orders within the selected data."
)

st.write(
    f"- Review the underlying risk assessment for "
    f"**{highest_risk_supplier['supplier_name']}**, "
    f"which has the highest recorded risk score "
    f"in the current selection."
)

st.write(
    "- Investigate procurement records, actual supplier "
    "delivery timestamps, warehouse processing and "
    "carrier performance before assigning responsibility "
    "for shipment delays."
)

st.caption(
    "These insights are generated from deterministic "
    "calculations, not an AI model. They represent "
    "investigation priorities rather than confirmed "
    "supplier performance failures. Rankings show "
    "one supplier when multiple suppliers share a value."
)

st.divider()

# =====================================================
# DETAILED SUPPLIER PERFORMANCE TABLE
# =====================================================

st.subheader("Detailed Supplier Performance")

display_df = filtered_df[
    [
        "supplier_id",
        "supplier_name",
        "supplier_region",
        "standard_lead_time_days",
        "supplier_risk_score",
        "total_orders",
        "delayed_orders",
        "supplier_delay_rate_pct",
        "avg_delay_days",
        "total_shipping_cost",
        "average_shipping_cost",
        "benchmark_gap_pp",
        "risk_status"
    ]
].copy()

display_df = display_df.sort_values(
    "supplier_delay_rate_pct",
    ascending=False
)

display_df = display_df.rename(
    columns={
        "supplier_id": "Supplier ID",
        "supplier_name": "Supplier Name",
        "supplier_region": "Region",
        "standard_lead_time_days": "Standard Lead Time (Days)",
        "supplier_risk_score": "Recorded Risk Score",
        "total_orders": "Supplier-Linked Orders",
        "delayed_orders": "Delayed Orders",
        "supplier_delay_rate_pct": "Associated Delay Rate (%)",
        "avg_delay_days": "Average Delay (Days)",
        "total_shipping_cost": "Total Shipping Cost ($)",
        "average_shipping_cost": "Average Shipping Cost ($)",
        "benchmark_gap_pp": "Benchmark Gap (pp)",
        "risk_status": "Benchmark Status"
    }
)

st.dataframe(
    display_df,
    width="stretch",
    hide_index=True,
    column_config={
        "Standard Lead Time (Days)": (
            st.column_config.NumberColumn(
                format="%d days"
            )
        ),
        "Recorded Risk Score": (
            st.column_config.NumberColumn(
                format="%d"
            )
        ),
        "Supplier-Linked Orders": (
            st.column_config.NumberColumn(
                format="localized"
            )
        ),
        "Delayed Orders": (
            st.column_config.NumberColumn(
                format="localized"
            )
        ),
        "Associated Delay Rate (%)": (
            st.column_config.NumberColumn(
                format="%.2f%%"
            )
        ),
        "Average Delay (Days)": (
            st.column_config.NumberColumn(
                format="%.2f days"
            )
        ),
        "Total Shipping Cost ($)": (
            st.column_config.NumberColumn(
                format="$%.2f"
            )
        ),
        "Average Shipping Cost ($)": (
            st.column_config.NumberColumn(
                format="$%.2f"
            )
        ),
        "Benchmark Gap (pp)": (
            st.column_config.NumberColumn(
                format="%+.2f pp"
            )
        )
    }
)

# =====================================================
# CSV EXPORT
# =====================================================

csv_data = display_df.to_csv(
    index=False,
    float_format="%.2f"
).encode("utf-8")

st.download_button(
    label="Download Supplier Analytics CSV",
    data=csv_data,
    file_name="opspilot_supplier_analytics.csv",
    mime="text/csv"
)

# =====================================================
# METHODOLOGY AND LIMITATIONS
# =====================================================

with st.expander("Data Methodology and Limitations"):

    st.markdown(
        """
        **Data Source**

        PostgreSQL view:
        `opspilot.vw_supplier_delay_risk`

        **Associated Delay Rate**

        Delayed orders divided by supplier-linked
        orders, multiplied by 100.

        Aggregated rates are calculated using order
        counts rather than averaging percentages.

        **Company Benchmark**

        Company-wide late shipment rate obtained
        from the executive KPI view.

        Comparisons are descriptive and depend on
        consistent shipment definitions across views.

        **Shipping Cost**

        Total associated shipping cost divided by
        supplier-linked order counts.

        These are shipment-related costs, not
        supplier procurement expenses.

        **Average Delay**

        Supplier-level average delay values weighted
        by associated order counts. Results are
        approximate because source averages are rounded.

        **Supplier Risk Score**

        Recorded supplier risk attribute. The scoring
        methodology and predictive validity have not
        been independently verified.

        **Standard Lead Time**

        Reference lead time recorded in the supplier
        data. It is not an actual observed delivery time.

        **Analytical Limitations**

        Supplier-associated shipment delays do not
        establish supplier fault or actual supplier
        delivery reliability.

        Warehouse processing, carrier performance
        and other operational factors may contribute
        to shipment delays.

        Supplier-linked order counts are not necessarily
        distinct company-wide orders unless the
        underlying SQL joins establish that relationship.

        Benchmark comparisons do not establish
        statistical significance or causation.

        All underlying operational data is synthetic.
        """
    )

st.divider()

st.caption(
    "OpsPilot | Business Analytics & Automation Workbench"
)