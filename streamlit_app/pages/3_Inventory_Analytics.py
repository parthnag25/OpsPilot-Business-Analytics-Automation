import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    load_inventory_risk,
    load_executive_kpis
)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Inventory Analytics | OpsPilot",
    page_icon="📦",
    layout="wide"
)

st.title("Inventory Analytics")

st.caption(
    "Monitor inventory performance, stockout exposure "
    "and category-level operational risks."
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
    load_inventory_risk.clear()
    load_executive_kpis.clear()
    st.rerun()

try:
    df = load_inventory_risk().copy()
    executive_kpis = load_executive_kpis()

except Exception as error:
    st.error(f"Unable to load inventory data: {error}")
    st.stop()

if df.empty or not executive_kpis:
    st.warning("Inventory or executive KPI data is unavailable.")
    st.stop()

numeric_columns = [
    "inventory_records",
    "stockout_records",
    "stockout_rate_pct",
    "avg_opening_stock",
    "avg_closing_stock",
    "avg_reorder_point"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="raise"
    )

company_stockout_rate = float(
    executive_kpis["stockout_rate_pct"]
)

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.divider()
st.sidebar.header("Inventory Filters")

categories = sorted(
    df["category"].unique().tolist()
)

all_categories = st.sidebar.checkbox(
    "All Categories",
    value=True
)

if all_categories:
    selected_categories = categories
else:
    selected_categories = st.sidebar.multiselect(
        "Select Categories",
        options=categories,
        default=[]
    )

category_df = df[
    df["category"].isin(selected_categories)
].copy()

subcategory_options = sorted(
    category_df["subcategory"].unique().tolist()
)

all_subcategories = st.sidebar.checkbox(
    "All Subcategories",
    value=True
)

if all_subcategories:
    selected_subcategories = subcategory_options
else:
    selected_subcategories = st.sidebar.multiselect(
        "Select Subcategories",
        options=subcategory_options,
        default=[]
    )

filtered_df = category_df[
    category_df["subcategory"].isin(
        selected_subcategories
    )
].copy()

if filtered_df.empty:
    st.warning(
        "No inventory records match the selected filters. "
        "Please select at least one category and subcategory."
    )
    st.stop()

st.caption(
    f"Showing {len(filtered_df)} of {len(df)} "
    f"category-subcategory groups across "
    f"{filtered_df['category'].nunique()} categories."
)

# =====================================================
# WEIGHTED KPI CALCULATIONS
# =====================================================

total_inventory_records = int(
    filtered_df["inventory_records"].sum()
)

total_stockout_records = int(
    filtered_df["stockout_records"].sum()
)

if total_inventory_records <= 0:
    st.warning("No valid inventory records are available.")
    st.stop()

stockout_rate = (
    total_stockout_records
    / total_inventory_records
    * 100
)

benchmark_gap = round(
    stockout_rate - company_stockout_rate,
    2
)

average_opening_stock = (
    filtered_df["avg_opening_stock"]
    * filtered_df["inventory_records"]
).sum() / total_inventory_records

average_closing_stock = (
    filtered_df["avg_closing_stock"]
    * filtered_df["inventory_records"]
).sum() / total_inventory_records

average_reorder_point = (
    filtered_df["avg_reorder_point"]
    * filtered_df["inventory_records"]
).sum() / total_inventory_records

filtered_df["stockout_rate_pct"] = (
    filtered_df["stockout_records"]
    / filtered_df["inventory_records"]
    * 100
)

filtered_df["benchmark_gap_pp"] = (
    filtered_df["stockout_rate_pct"]
    - company_stockout_rate
)

highest_risk = filtered_df.sort_values(
    "stockout_rate_pct",
    ascending=False
).iloc[0]

lowest_risk = filtered_df.sort_values(
    "stockout_rate_pct",
    ascending=True
).iloc[0]

above_benchmark = int(
    (
        filtered_df["stockout_rate_pct"]
        > company_stockout_rate
    ).sum()
)

# =====================================================
# KPI CARDS
# =====================================================

st.subheader("Inventory Performance Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Inventory Records",
    f"{total_inventory_records:,}"
)

col2.metric(
    "Stockout Records",
    f"{total_stockout_records:,}"
)

col3.metric(
    "Stockout Rate",
    f"{stockout_rate:.2f}%",
    delta=(
        "0.00 pp vs company"
        if benchmark_gap == 0
        else f"{benchmark_gap:+.2f} pp vs company"
    ),
    delta_color=(
        "off" if benchmark_gap == 0 else "inverse"
    )
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Closing Stock",
    f"{average_closing_stock:,.2f}"
)

col5.metric(
    "Average Reorder Point",
    f"{average_reorder_point:,.2f}"
)

col6.metric(
    "Highest-Risk Subcategory",
    str(highest_risk["subcategory"])
)

col6.caption(
    f"Stockout rate: "
    f"{highest_risk['stockout_rate_pct']:.2f}%"
)

st.caption(
    f"Company-wide stockout benchmark: "
    f"{company_stockout_rate:.2f}%."
)

st.divider()

# =====================================================
# CATEGORY-LEVEL AGGREGATION
# =====================================================

category_summary = (
    filtered_df.groupby(
        "category",
        as_index=False
    )
    .agg(
        inventory_records=("inventory_records", "sum"),
        stockout_records=("stockout_records", "sum")
    )
)

category_summary["stockout_rate_pct"] = (
    category_summary["stockout_records"]
    / category_summary["inventory_records"]
    * 100
)

category_summary["benchmark_gap_pp"] = (
    category_summary["stockout_rate_pct"]
    - company_stockout_rate
)

category_summary["risk_status"] = (
    category_summary["stockout_rate_pct"].apply(
        lambda rate: (
            "Above Benchmark"
            if rate > company_stockout_rate
            else "At or Below Benchmark"
        )
    )
)

filtered_df["risk_status"] = (
    filtered_df["stockout_rate_pct"].apply(
        lambda rate: (
            "Above Benchmark"
            if rate > company_stockout_rate
            else "At or Below Benchmark"
        )
    )
)

filtered_df["subcategory_label"] = (
    filtered_df["category"]
    + " | "
    + filtered_df["subcategory"]
)

risk_colors = {
    "Above Benchmark": "#EF4444",
    "At or Below Benchmark": "#3B82F6"
}

category_colors = {
    "Apparel": "#3B82F6",
    "Electronics": "#8B5CF6",
    "Grocery": "#22C55E",
    "Health & Personal Care": "#EC4899",
    "Home Goods": "#F59E0B",
    "Office Supplies": "#14B8A6"
}

# =====================================================
# CATEGORY STOCKOUT PERFORMANCE
# =====================================================

st.subheader("Category-Level Stockout Performance")

category_chart = px.bar(
    category_summary.sort_values(
        "stockout_rate_pct",
        ascending=False
    ),
    x="category",
    y="stockout_rate_pct",
    color="risk_status",
    color_discrete_map=risk_colors,
    text="stockout_rate_pct",
    labels={
        "category": "Product Category",
        "stockout_rate_pct": "Stockout Rate (%)",
        "risk_status": "Benchmark Status"
    },
    hover_data={
        "inventory_records": ":,",
        "stockout_records": ":,",
        "benchmark_gap_pp": ":.2f"
    }
)

category_chart.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

category_chart.add_hline(
    y=company_stockout_rate,
    line_dash="dash",
    line_color="#FBBF24",
    annotation_text=(
        f"Company: {company_stockout_rate:.2f}%"
    )
)

category_chart.update_layout(
    height=430,
    legend=dict(
        orientation="h",
        y=1.15,
        x=0
    ),
    margin=dict(t=75, b=60)
)

category_chart.update_yaxes(
    range=[
        0,
        max(
            float(
                category_summary[
                    "stockout_rate_pct"
                ].max()
            ),
            company_stockout_rate
        ) * 1.25
    ]
)

st.plotly_chart(
    category_chart,
    width="stretch"
)

# =====================================================
# SUBCATEGORY RISK RANKING
# =====================================================

st.subheader("Subcategory Stockout Risk Ranking")

subcategory_chart = px.bar(
    filtered_df.sort_values(
        "stockout_rate_pct",
        ascending=True
    ),
    x="stockout_rate_pct",
    y="subcategory_label",
    orientation="h",
    color="risk_status",
    color_discrete_map=risk_colors,
    text="stockout_rate_pct",
    labels={
        "subcategory_label": "Category / Subcategory",
        "stockout_rate_pct": "Stockout Rate (%)",
        "risk_status": "Benchmark Status"
    },
    hover_data={
        "inventory_records": ":,",
        "stockout_records": ":,",
        "benchmark_gap_pp": ":.2f"
    }
)

subcategory_chart.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)

subcategory_chart.add_vline(
    x=company_stockout_rate,
    line_dash="dash",
    line_color="#FBBF24",
    annotation_text=(
        f"Company: {company_stockout_rate:.2f}%"
    )
)

subcategory_chart.update_layout(
    height=max(400, len(filtered_df) * 35),
    legend=dict(
        orientation="h",
        y=1.12,
        x=0
    ),
    margin=dict(t=75, r=65)
)

subcategory_chart.update_xaxes(
    range=[
        0,
        max(
            float(filtered_df["stockout_rate_pct"].max()),
            company_stockout_rate
        ) * 1.25
    ]
)

st.plotly_chart(
    subcategory_chart,
    width="stretch"
)

st.divider()

# =====================================================
# STOCKOUT CONTRIBUTION
# =====================================================

left_col, right_col = st.columns(2)

with left_col:

    st.subheader("Stockout Record Contribution")

    if total_stockout_records > 0:

        contribution_chart = px.pie(
    category_summary,
    names="category",
    values="stockout_records",
    color="category",
    color_discrete_map=category_colors,
    hole=0.55
)

        contribution_chart.update_traces(
            textposition="inside",
            textinfo="percent"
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
        st.info("No stockout records in this selection.")

    st.caption(
        "Each category's contribution to stockout "
        "records within the selected inventory groups."
    )

# =====================================================
# INVENTORY VOLUME VS STOCKOUT RATE
# =====================================================

with right_col:

    st.subheader("Inventory Volume vs Stockout Rate")

    volume_chart = px.scatter(
        filtered_df,
        x="inventory_records",
        y="stockout_rate_pct",
        color="category",
        color_discrete_map=category_colors,
        size="stockout_records",
        hover_name="subcategory",
        size_max=45,
        labels={
            "inventory_records": "Inventory Records",
            "stockout_rate_pct": "Stockout Rate (%)",
            "category": "Category",
            "stockout_records": "Stockout Records"
        }
    )

    volume_chart.add_hline(
        y=company_stockout_rate,
        line_dash="dash",
        line_color="#FBBF24"
    )

    volume_chart.update_layout(
        height=430,
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )

    st.plotly_chart(
        volume_chart,
        width="stretch"
    )

    st.caption(
        "Bubble size represents the number of "
        "stockout records."
    )

st.divider()

# =====================================================
# INVENTORY STOCK LEVEL ANALYSIS
# =====================================================

st.subheader("Inventory Stock Level Analysis")

stock_summary = filtered_df.copy()

stock_summary["weighted_opening"] = (
    stock_summary["avg_opening_stock"]
    * stock_summary["inventory_records"]
)

stock_summary["weighted_closing"] = (
    stock_summary["avg_closing_stock"]
    * stock_summary["inventory_records"]
)

stock_summary["weighted_reorder"] = (
    stock_summary["avg_reorder_point"]
    * stock_summary["inventory_records"]
)

stock_summary = (
    stock_summary.groupby(
        "category",
        as_index=False
    )
    .agg(
        inventory_records=("inventory_records", "sum"),
        weighted_opening=("weighted_opening", "sum"),
        weighted_closing=("weighted_closing", "sum"),
        weighted_reorder=("weighted_reorder", "sum")
    )
)

stock_summary["Average Opening Stock"] = (
    stock_summary["weighted_opening"]
    / stock_summary["inventory_records"]
)

stock_summary["Average Closing Stock"] = (
    stock_summary["weighted_closing"]
    / stock_summary["inventory_records"]
)

stock_summary["Average Reorder Point"] = (
    stock_summary["weighted_reorder"]
    / stock_summary["inventory_records"]
)

stock_chart_df = stock_summary.melt(
    id_vars=["category"],
    value_vars=[
        "Average Opening Stock",
        "Average Closing Stock",
        "Average Reorder Point"
    ],
    var_name="Inventory Metric",
    value_name="Average Units"
)

stock_chart = px.bar(
    stock_chart_df,
    x="category",
    y="Average Units",
    color="Inventory Metric",
    barmode="group",
    color_discrete_map={
        "Average Opening Stock": "#3B82F6",
        "Average Closing Stock": "#14B8A6",
        "Average Reorder Point": "#F59E0B"
    },
    labels={
        "category": "Product Category"
    }
)
stock_chart.update_traces(
    hovertemplate=(
        "Category: %{x}<br>"
        "Average Units: %{y:,.2f}"
        "<extra>%{fullData.name}</extra>"
    )
)

stock_chart.update_layout(
    height=450,
    legend=dict(
        orientation="h",
        y=1.12,
        x=0
    )
)

st.plotly_chart(
    stock_chart,
    width="stretch"
)

st.caption(
    "Stock levels are weighted averages based on "
    "inventory record counts. Category averages do not "
    "establish individual SKU availability or reorder compliance."
)

st.divider()

# =====================================================
# DETERMINISTIC OPERATIONAL INSIGHTS
# =====================================================

st.subheader("Operational Insights")

if benchmark_gap > 0:

    st.warning(
        f"Selected inventory groups have a stockout "
        f"rate of {stockout_rate:.2f}%, which is "
        f"{benchmark_gap:.2f} percentage points above "
        f"the company benchmark."
    )

elif benchmark_gap < 0:

    st.success(
        f"Selected inventory groups have a stockout "
        f"rate of {stockout_rate:.2f}%, which is "
        f"{abs(benchmark_gap):.2f} percentage points "
        f"below the company benchmark."
    )

else:

    st.info(
        "The selected stockout rate is aligned with "
        "the company benchmark to two decimal places."
    )

insight_col1, insight_col2 = st.columns(2)

with insight_col1:

    st.markdown("#### Highest Stockout Rate")

    st.write(
        f"**{highest_risk['subcategory']}** "
        f"({highest_risk['category']})"
    )

    st.write(
        f"Stockout rate: "
        f"**{highest_risk['stockout_rate_pct']:.2f}%**"
    )

    st.write(
        f"Stockout records: "
        f"**{int(highest_risk['stockout_records']):,}**"
    )

with insight_col2:

    st.markdown("#### Lowest Stockout Rate")

    st.write(
        f"**{lowest_risk['subcategory']}** "
        f"({lowest_risk['category']})"
    )

    st.write(
        f"Stockout rate: "
        f"**{lowest_risk['stockout_rate_pct']:.2f}%**"
    )

    st.write(
        f"Stockout records: "
        f"**{int(lowest_risk['stockout_records']):,}**"
    )

highest_volume_risk = filtered_df.sort_values(
    "stockout_records",
    ascending=False
).iloc[0]

st.info(
    f"{above_benchmark} of {len(filtered_df)} selected "
    f"category-subcategory groups are above the "
    f"company stockout benchmark."
)

st.markdown("#### Recommended Investigation Priorities")

st.write(
    f"- Review **{highest_risk['subcategory']}** "
    f"for its elevated relative stockout rate."
)

st.write(
    f"- Review **{highest_volume_risk['subcategory']}** "
    f"({highest_volume_risk['category']}) for its "
    f"stockout record volume of "
    f"**{int(highest_volume_risk['stockout_records']):,}**."
)

st.write(
    "- Investigate SKU-level demand variability, "
    "replenishment lead times and inventory policies "
    "before assigning root causes."
)

st.caption(
    "These insights are generated from deterministic "
    "calculations, not an AI model. Investigation "
    "priorities are not confirmed root causes."
)

st.divider()

# =====================================================
# DETAILED INVENTORY PERFORMANCE TABLE
# =====================================================

st.subheader("Detailed Inventory Performance")

display_df = filtered_df[
    [
        "category",
        "subcategory",
        "inventory_records",
        "stockout_records",
        "stockout_rate_pct",
        "avg_opening_stock",
        "avg_closing_stock",
        "avg_reorder_point",
        "benchmark_gap_pp",
        "risk_status"
    ]
].copy()

display_df = display_df.sort_values(
    "stockout_rate_pct",
    ascending=False
)

display_df = display_df.rename(
    columns={
        "category": "Category",
        "subcategory": "Subcategory",
        "inventory_records": "Inventory Records",
        "stockout_records": "Stockout Records",
        "stockout_rate_pct": "Stockout Rate (%)",
        "avg_opening_stock": "Average Opening Stock",
        "avg_closing_stock": "Average Closing Stock",
        "avg_reorder_point": "Average Reorder Point",
        "benchmark_gap_pp": "Benchmark Gap (pp)",
        "risk_status": "Benchmark Status"
    }
)

st.dataframe(
    display_df,
    width="stretch",
    hide_index=True,
    column_config={
        "Inventory Records": st.column_config.NumberColumn(
            format="localized"
        ),
        "Stockout Records": st.column_config.NumberColumn(
            format="localized"
        ),
        "Stockout Rate (%)": st.column_config.NumberColumn(
            format="%.2f%%"
        ),
        "Average Opening Stock": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Average Closing Stock": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Average Reorder Point": st.column_config.NumberColumn(
            format="%.2f"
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
    label="Download Inventory Analytics CSV",
    data=csv_data,
    file_name="opspilot_inventory_analytics.csv",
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
        `opspilot.vw_product_stockout_risk`

        **Stockout Rate**

        Stockout records divided by total inventory
        records, multiplied by 100.

        **Benchmark**

        Company-wide stockout rate obtained from
        the executive KPI view.

        **Weighted Stock Levels**

        Subcategory-level average stock quantities
        are weighted by inventory record counts.
        Results are approximate because source
        averages are rounded.

        **Analytical Granularity**

        Category and subcategory-level analysis.
        Individual SKU and warehouse-level inventory
        information is not available in this view.

        **Limitations**

        Stockout records do not directly measure
        lost sales, customer demand or lost revenue.

        Benchmark comparisons are descriptive and
        do not establish statistical significance
        or confirmed root causes.

        All underlying operational data is synthetic.
        """
    )

st.divider()

st.caption(
    "OpsPilot | Business Analytics & Automation Workbench"
)