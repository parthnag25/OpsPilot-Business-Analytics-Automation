import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Locate the existing Python backend
BASE_DIR = Path(__file__).resolve().parents[2]
PYTHON_DIR = BASE_DIR / "python"

if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

from analytics_tools import (
    get_executive_kpis,
    get_warehouse_performance,
    get_product_stockout_risk,
    get_supplier_delay_risk,
    get_customer_segment_performance,
    get_issue_candidates
)


@st.cache_data(ttl=300)
def load_executive_kpis():
    return get_executive_kpis()


@st.cache_data(ttl=300)
def load_warehouse_performance():
    return pd.DataFrame(get_warehouse_performance())


@st.cache_data(ttl=300)
def load_inventory_risk():
    return pd.DataFrame(get_product_stockout_risk())


@st.cache_data(ttl=300)
def load_supplier_risk():
    return pd.DataFrame(get_supplier_delay_risk())


@st.cache_data(ttl=300)
def load_customer_performance():
    return pd.DataFrame(get_customer_segment_performance())


@st.cache_data(ttl=300)
def load_issue_candidates():
    return pd.DataFrame(get_issue_candidates())