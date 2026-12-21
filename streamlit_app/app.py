import streamlit as st

# Page configuration
st.set_page_config(
    page_title="OpsPilot | Business Operations",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.title("OpsPilot")
    st.caption("Business Analytics & Automation")

    st.divider()

    st.subheader("Workspace")
    st.write("Business Operations")
    st.write("Supply Chain Analytics")
    st.write("AI-Assisted Decision Support")

    st.divider()

    st.caption("SYSTEM ENVIRONMENT")
    st.write("Database: PostgreSQL")
    st.write("AI Model: Qwen3 8B")
    st.write("Inference: Local Ollama")
    st.write("Dataset: Synthetic")

    st.divider()
    st.caption("Developed by Parth Nag")

# Main header
st.title("OpsPilot")
st.subheader("Business Analytics & Automation Workbench")

st.markdown(
    """
    An integrated analytics platform designed to monitor
    operational performance, identify business risks,
    investigate performance gaps and support
    evidence-based decision-making.
    """
)

st.divider()

# Platform capabilities
st.subheader("Platform Capabilities")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Operational Analytics")
    st.write(
        "Monitor business KPIs, warehouse performance, "
        "inventory availability and shipment efficiency."
    )

with col2:
    st.markdown("### Risk Intelligence")
    st.write(
        "Identify operational risk candidates, "
        "prioritize investigations and compare performance."
    )

with col3:
    st.markdown("### AI Decision Support")
    st.write(
        "Generate evidence-based business insights "
        "and investigation recommendations using a local LLM."
    )

st.divider()

# Application modules
st.subheader("Analytics Workspace")

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown("#### Executive Overview")
        st.write("Company-wide KPIs and operational performance.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### Warehouse Analytics")
        st.write("Shipment delays and warehouse benchmarking.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### Inventory Analytics")
        st.write("Product availability and stockout risk.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### Supplier Analytics")
        st.write("Supplier-associated shipment delay analysis.")
        st.caption("Planned module")

with col2:
    with st.container(border=True):
        st.markdown("#### Customer Analytics")
        st.write("Customer segment performance and trends.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### Operational Risk Center")
        st.write("Risk identification and investigation priorities.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### AI Operations Assistant")
        st.write("Natural-language operational analysis.")
        st.caption("Planned module")

    with st.container(border=True):
        st.markdown("#### Business Requirements")
        st.write("Business requirements and Jira-style user stories.")
        st.caption("Planned module")

st.divider()

# Footer
st.caption(
    "OpsPilot | Business Analytics & AI Portfolio Project | "
    "Synthetic operational dataset"
)