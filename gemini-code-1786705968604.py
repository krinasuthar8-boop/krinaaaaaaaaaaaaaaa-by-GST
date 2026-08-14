import os
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales & Dispatch Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 Sales & Dispatch Register Analytics")
st.markdown(
    "Explore, analyze, and reconcile your **Sales** and **Dispatch** data."
)

# -----------------------------------------------------------------------------
# Data Loading Function
# -----------------------------------------------------------------------------
DEFAULT_SALES_FILE = "02_sales_register.csv"
DEFAULT_DISPATCH_FILE = "03_dispatch_register.csv"


@st.cache_data
def load_csv(file_path_or_buffer):
    try:
        df = pd.read_csv(file_path_or_buffer)
        # Clean column names by stripping leading/trailing whitespace
        df.columns = df.columns.astype(str).str.strip()
        return df
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None


# Sidebar controls
st.sidebar.header("📁 Data Source Configuration")

# Sales Register Loading
uploaded_sales = st.sidebar.file_uploader(
    "Upload Sales Register (CSV)", type=["csv"], key="sales_upload"
)
if uploaded_sales is not None:
    sales_df = load_csv(uploaded_sales)
elif os.path.exists(DEFAULT_SALES_FILE):
    sales_df = load_csv(DEFAULT_SALES_FILE)
    st.sidebar.success(f"Loaded local `{DEFAULT_SALES_FILE}`")
else:
    sales_df = None

# Dispatch Register Loading
uploaded_dispatch = st.sidebar.file_uploader(
    "Upload Dispatch Register (CSV)", type=["csv"], key="dispatch_upload"
)
if uploaded_dispatch is not None:
    dispatch_df = load_csv(uploaded_dispatch)
elif os.path.exists(DEFAULT_DISPATCH_FILE):
    dispatch_df = load_csv(DEFAULT_DISPATCH_FILE)
    st.sidebar.success(f"Loaded local `{DEFAULT_DISPATCH_FILE}`")
else:
    dispatch_df = None

# Ensure both files are loaded before rendering dashboard
if sales_df is None or dispatch_df is None:
    st.warning(
        "⚠️ Please make sure `02_sales_register.csv` and `03_dispatch_register.csv` "
        "are placed in the root directory, or upload them using the sidebar."
    )
    st.stop()

# -----------------------------------------------------------------------------
# Dashboard Navigation Tabs
# -----------------------------------------------------------------------------
tab_sales, tab_dispatch, tab_reconciliation, tab_raw = st.tabs(
    [
        "📈 Sales Overview",
        "🚚 Dispatch Overview",
        "🔄 Sales vs Dispatch Reconciliation",
        "📋 Raw Data Explorer",
    ]
)

# -----------------------------------------------------------------------------
# Tab 1: Sales Overview
# -----------------------------------------------------------------------------
with tab_sales:
    st.header("Sales Performance Overview")

    num_cols_sales = sales_df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols_sales = sales_df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Sales Records", f"{len(sales_df):,}")

    val_col_sales = None
    if num_cols_sales:
        val_col_sales = col2.selectbox(
            "Select Sales Value / Amount Column:",
            num_cols_sales,
            key="s_val",
        )
        total_val = sales_df[val_col_sales].sum()
        col3.metric("Total Sales Value", f"{total_val:,.2f}")

    st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        if val_col_sales:
            st.subheader("Sales Value Distribution")
            fig_hist = px.histogram(
                sales_df,
                x=val_col_sales,
                nbins=30,
                title="Sales Value Distribution",
                template="plotly_white",
            )
            st.plotly_chart(fig_hist, use_container_width=True)

    with c2:
        if cat_cols_sales and val_col_sales:
            group_col = st.selectbox(
                "Group By Column:", cat_cols_sales, key="s_group"
            )
            top_grouped = (
                sales_df.groupby(group_col)[val_col_sales]
                .sum()
                .nlargest(10)
                .reset_index()
            )
            fig_bar = px.bar(
                top_grouped,
                x=group_col,
                y=val_col_sales,
                title=f"Top 10 {group_col} by {val_col_sales}",
                template="plotly_white",
            )
            st.plotly_chart(fig_bar, use_container_width=True)

# -----------------------------------------------------------------------------
# Tab 2: Dispatch Overview
# -----------------------------------------------------------------------------
with tab_dispatch:
    st.header("Dispatch Overview")

    num_cols_disp = dispatch_df.select_dtypes(
        include=["number"]
    ).columns.tolist()
    cat_cols_disp = dispatch_df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    d_col1, d_col2, d_col3 = st.columns(3)
    d_col1.metric("Total Dispatch Records", f"{len(dispatch_df):,}")

    val_col_disp = None
    if num_cols_disp:
        val_col_disp = d_col2.selectbox(
            "Select Dispatch Quantity / Volume Column:",
            num_cols_disp,
            key="d_val",
        )
        total_disp_qty = dispatch_df[val_col_disp].sum()
        d_col3.metric("Total Dispatched Units/Value", f"{total_disp_qty:,.2f}")

    st.markdown("---")

    dc1, dc2 = st.columns(2)
    with dc1:
        if val_col_disp:
            st.subheader("Dispatch Volume Distribution")
            fig_disp_hist = px.histogram(
                dispatch_df,
                x=val_col_disp,
                nbins=30,
                title="Dispatch Metric Distribution",
                color_discrete_sequence=["#2E8B57"],
                template="plotly_white",
            )
            st.plotly_chart(fig_disp_hist, use_container_width=True)

    with dc2:
        if cat_cols_disp and val_col_disp:
            disp_group_col = st.selectbox(
                "Group By Column:", cat_cols_disp, key="d_group"
            )
            top_disp_grouped = (
                dispatch_df.groupby(disp_group_col)[val_col_disp]
                .sum()
                .nlargest(10)
                .reset_index()
            )
            fig_disp_bar = px.bar(
                top_disp_grouped,
                x=disp_group_col,
                y=val_col_disp,
                title=f"Top 10 {disp_group_col} by {val_col_disp}",
                color_discrete_sequence=["#2E8B57"],
                template="plotly_white",
            )
            st.plotly_chart(fig_disp_bar, use_container_width=True)

# -----------------------------------------------------------------------------
# Tab 3: Reconciliation / Comparison
# -----------------------------------------------------------------------------
with tab_reconciliation:
    st.header("Sales vs. Dispatch Reconciliation")
    st.markdown(
        "Match orders/invoices between **Sales Register** and **Dispatch Register** to find discrepancies."
    )

    r_col1, r_col2 = st.columns(2)
    with r_col1:
        sales_key = st.selectbox(
            "Select Order/Invoice Identifier (Sales):",
            sales_df.columns,
            key="rec_s_key",
        )
    with r_col2:
        dispatch_key = st.selectbox(
            "Select Order/Invoice Identifier (Dispatch):",
            dispatch_df.columns,
            key="rec_d_key",
        )

    join_type = st.radio(
        "Select Reconciliation Mode:",
        ["Outer Join (All Records)", "Inner Join (Matched Only)", "Left Join (Sales Unmatched Check)"],
        horizontal=True,
    )

    how_map = {
        "Outer Join (All Records)": "outer",
        "Inner Join (Matched Only)": "inner",
        "Left Join (Sales Unmatched Check)": "left",
    }

    if st.button("Run Reconciliation Analysis", type="primary"):
        merged_df = pd.merge(
            sales_df,
            dispatch_df,
            left_on=sales_key,
            right_on=dispatch_key,
            how=how_map[join_type],
            suffixes=("_Sales", "_Dispatch"),
        )

        st.success(f"Reconciliation completed! Total result rows: {len(merged_df):,}")
        st.dataframe(merged_df, use_container_width=True)

        # Download button for reconciled data
        csv_data = merged_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Reconciliation Report (CSV)",
            data=csv_data,
            file_name="sales_vs_dispatch_reconciliation.csv",
            mime="text/csv",
        )

# -----------------------------------------------------------------------------
# Tab 4: Raw Data Explorer
# -----------------------------------------------------------------------------
with tab_raw:
    st.header("Raw Register Datasets")

    with st.expander("📄 Sales Register Raw Data", expanded=True):
        st.dataframe(sales_df, use_container_width=True)

    with st.expander("📄 Dispatch Register Raw Data", expanded=True):
        st.dataframe(dispatch_df, use_container_width=True)