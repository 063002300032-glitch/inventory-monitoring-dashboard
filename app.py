
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Inventory Monitoring Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Inventory Monitoring Dashboard")
st.caption("Raw Material Inventory Monitoring")

st.divider()

# ==========================================
# 2. UPLOAD EXCEL
# ==========================================

uploaded_file = st.file_uploader(
    "Upload Master Code Excel File",
    type=["xlsx"]
)

if uploaded_file is None:
    st.info("Silakan upload file Master Code Excel untuk membuka dashboard.")
    st.stop()

# Read workbook
excel = pd.ExcelFile(uploaded_file)

master_sheet = next(
    (s for s in excel.sheet_names if "master" in s.lower()),
    None
)

if master_sheet is None:
    st.error("Sheet Master Code tidak ditemukan.")
    st.stop()

df = pd.read_excel(
    uploaded_file,
    sheet_name=master_sheet
)

# ==========================================
# 3. DATA CLEANING
# ==========================================

required_columns = [
    "Filter",
    "Description",
    "Status"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error(f"Kolom berikut tidak ditemukan: {missing}")
    st.stop()

df = df[df["Status"].notna()].copy()

df["Status"] = (
    df["Status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

df["Status"] = df["Status"].replace({
    "no expiry": "no exp data",
    "no exp data": "no exp data",
    "safe": "safe",
    "expired risk": "expired risk"
})

df["Status"] = df["Status"].map({
    "safe": "SAFE",
    "expired risk": "EXPIRED RISK",
    "no exp data": "NO EXP DATA"
})

df = df.dropna(subset=["Status"])

df["Filter"] = df["Filter"].astype(str)

# ==========================================
# 4. STATUS SUMMARY
# ==========================================

status_order = [
    "SAFE",
    "EXPIRED RISK",
    "NO EXP DATA"
]

status_count = (
    df["Status"]
    .value_counts()
    .reindex(status_order, fill_value=0)
)

total_material = len(df)

status_colors = {
    "SAFE": "#16A34A",
    "EXPIRED RISK": "#DC2626",
    "NO EXP DATA": "#D97706"
}

st.subheader("Inventory Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Materials",
    f"{total_material:,}"
)

col2.metric(
    "SAFE",
    f"{status_count['SAFE']:,}"
)

col3.metric(
    "EXPIRED RISK",
    f"{status_count['EXPIRED RISK']:,}"
)

col4.metric(
    "NO EXP DATA",
    f"{status_count['NO EXP DATA']:,}"
)

# ==========================================
# 5. STATUS VISUALIZATION
# ==========================================

st.divider()
st.subheader("Inventory Status Distribution")

left, right = st.columns(2)

with left:
    fig = px.pie(
        names=status_count.index,
        values=status_count.values,
        hole=0.55,
        color=status_count.index,
        color_discrete_map=status_colors
    )

    fig.update_layout(
        height=380,
        legend_title="Inventory Status"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    summary = pd.DataFrame({
        "Status": status_count.index,
        "Number of Materials": status_count.values
    })

    fig = px.bar(
        summary,
        x="Status",
        y="Number of Materials",
        color="Status",
        color_discrete_map=status_colors,
        text="Number of Materials"
    )

    fig.update_layout(
        height=380,
        showlegend=False,
        yaxis_title="Number of Materials"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 6. MATERIAL SELECTION
# ==========================================

st.divider()
st.subheader("Material Detail")

material_options = (
    df[["Filter", "Description"]]
    .dropna(subset=["Filter"])
    .drop_duplicates(subset=["Filter"])
    .copy()
)

material_options = material_options.sort_values("Filter")

selected_code = st.selectbox(
    "Select Material Code",
    material_options["Filter"].tolist()
)

data = df[
    df["Filter"] == selected_code
].iloc[0]

st.markdown(f"### {data['Description']}")

status = data["Status"]

st.markdown(
    f"**Inventory Status:** :green[{status}]"
    if status == "SAFE"
    else (
        f"**Inventory Status:** :red[{status}]"
        if status == "EXPIRED RISK"
        else f"**Inventory Status:** :orange[{status}]"
    )
)

# ==========================================
# 7. INVENTORY INFORMATION
# ==========================================

st.markdown("#### Inventory Information")

def get_number(column):
    if column not in df.columns:
        return None

    return pd.to_numeric(
        pd.Series([data[column]]),
        errors="coerce"
    ).iloc[0]

def show_metric(column, label):
    value = get_number(column)

    if pd.notna(value):
        return f"{value:,.2f}"

    return "-"

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Available Stock",
    show_metric("Stock_AVA", "Available Stock")
)

c2.metric(
    "Safety Stock",
    show_metric("Safety Stock", "Safety Stock")
)

c3.metric(
    "Maximum Stock",
    show_metric("Max Stock", "Maximum Stock")
)

c4.metric(
    "Average Usage / Day",
    show_metric("Average Usage/Hari", "Average Usage")
)

# ==========================================
# 8. EXPIRY MONITORING
# ==========================================

st.markdown("#### Expiry Monitoring")

d1, d2, d3 = st.columns(3)

d1.info(f"DII Date: {data.get('DII Date', '-')}")
d2.info(f"Estimated DII: {data.get('DII Est', '-')}")
d3.info(f"Expiry Date: {data.get('EXP Date', '-')}")

# ==========================================
# 9. MONTHLY MATERIAL USAGE
# ==========================================

st.divider()
st.subheader("Monthly Material Usage")

monthly_map = {
    "Usage January": "January",
    "Usage February": "February",
    "Usage March": "March",
    "Usage April": "April",
    "Usage May": "May",
    "Usage June": "June",
    "Forecast Usage Juli": "July"
}

available_months = {
    col: label
    for col, label in monthly_map.items()
    if col in df.columns
}

if available_months:

    usage_data = pd.DataFrame({
        "Month": list(available_months.values()),
        "Usage": [
            pd.to_numeric(
                pd.Series([data[col]]),
                errors="coerce"
            ).iloc[0]
            for col in available_months
        ]
    })

    usage_data["Usage"] = usage_data["Usage"].fillna(0)

    fig = px.bar(
        usage_data,
        x="Month",
        y="Usage",
        text="Usage"
    )

    fig.update_traces(
        marker_color="#3976A8",
        texttemplate="%{text:,.0f}",
        textposition="outside"
    )

    fig.update_layout(
        height=420,
        xaxis_title="Month",
        yaxis_title="Usage",
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Data penggunaan bulanan tidak ditemukan.")

# ==========================================
# 10. FOOTER
# ==========================================

st.divider()

st.caption(
    "Inventory Monitoring Dashboard | "
    "Raw Material Inventory Monitoring"
)

