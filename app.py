
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Inventory Monitoring System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. CUSTOM CSS - LIGHT CORPORATE THEME
# ==========================================

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #F4F7FB !important;
    color: #172B4D !important;
}

/* MAIN CONTENT TEXT */
.stApp p,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp label,
.stApp span,
.stApp .stMarkdown,
.stApp [data-testid="stWidgetLabel"] {
    color: #172B4D;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #172B4D !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* SIDEBAR INPUT */
[data-testid="stSidebar"] input {
    color: #172B4D !important;
    background-color: #FFFFFF !important;
}

/* MAIN TITLE */
.main-title {
    color: #172B4D !important;
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 3px;
}

.subtitle {
    color: #64748B !important;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    color: #172B4D !important;
    font-size: 20px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
}

/* KPI CARDS */
.kpi-card {
    background-color: #FFFFFF !important;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E7ECF3;
    box-shadow: 0 2px 8px rgba(23,43,77,0.05);
    min-height: 125px;
}

.kpi-label {
    color: #64748B !important;
    font-size: 13px;
    font-weight: 600;
}

.kpi-value {
    color: #172B4D !important;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.kpi-description {
    color: #94A3B8 !important;
    font-size: 11px;
    margin-top: 5px;
}

/* PANEL */
.panel {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E7ECF3;
    margin-bottom: 15px;
}

/* STATUS */
.status-safe {
    background: #DCFCE7 !important;
    color: #15803D !important;
    padding: 7px 14px;
    border-radius: 20px;
    font-weight: 700;
    display: inline-block;
}

.status-risk {
    background: #FEE2E2 !important;
    color: #B91C1C !important;
    padding: 7px 14px;
    border-radius: 20px;
    font-weight: 700;
    display: inline-block;
}

.status-noexp {
    background: #FEF3C7 !important;
    color: #B45309 !important;
    padding: 7px 14px;
    border-radius: 20px;
    font-weight: 700;
    display: inline-block;
}

/* METRIC */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E7ECF3;
    padding: 15px;
    border-radius: 12px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #172B4D !important;
}

/* INPUT AND SELECTBOX */
.stSelectbox div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #172B4D !important;
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
}

/* REMOVE STREAMLIT DEFAULT ELEMENTS */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 20px 0;">
        <div style="font-size:35px;">📦</div>
        <h2 style="margin-bottom:0;">INVENTORY</h2>
        <p style="font-size:12px;color:#CBD5E0;">
            MONITORING SYSTEM
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Navigation")

    page = st.radio(
        "Menu",
        ["Overview", "Material Detail"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### Data Source")

    uploaded_file = st.file_uploader(
        "Upload Master Code",
        type=["xlsx"]
    )

    st.markdown("---")

    st.caption("Raw Material Inventory Monitoring")
    st.caption("Dashboard Prototype | 2026")

# ==========================================
# 4. DATA LOADING
# ==========================================

st.markdown(
    '<div class="main-title">INVENTORY MONITORING SYSTEM</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Raw Material Inventory Monitoring Dashboard</div>',
    unsafe_allow_html=True
)

if uploaded_file is None:
    st.info(
        "Silakan upload file Master Code Excel melalui sidebar "
        "untuk menampilkan informasi dashboard."
    )
    st.stop()

try:
    excel = pd.ExcelFile(uploaded_file)

    master_sheet = next(
        (
            sheet for sheet in excel.sheet_names
            if "master" in sheet.lower()
        ),
        None
    )

    if master_sheet is None:
        st.error("Sheet Master Code tidak ditemukan.")
        st.stop()

    df = pd.read_excel(
        uploaded_file,
        sheet_name=master_sheet
    )

except Exception as e:
    st.error(f"Gagal membaca file Excel: {e}")
    st.stop()

# ==========================================
# 5. DATA CLEANING
# ==========================================

required_columns = [
    "Filter",
    "Description",
    "Status"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(f"Kolom tidak ditemukan: {missing_columns}")
    st.stop()

df = df.dropna(subset=["Filter"]).copy()

df["Filter"] = df["Filter"].astype(str).str.strip()

df["Status"] = (
    df["Status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

status_mapping = {
    "safe": "SAFE",
    "expired risk": "EXPIRED RISK",
    "no exp data": "NO EXP DATA",
    "no expiry": "NO EXP DATA"
}

df["Status"] = df["Status"].map(status_mapping)

df = df.dropna(subset=["Status"]).copy()

status_order = [
    "SAFE",
    "EXPIRED RISK",
    "NO EXP DATA"
]

status_colors = {
    "SAFE": "#16A36A",
    "EXPIRED RISK": "#DC3545",
    "NO EXP DATA": "#E5A52B"
}

status_count = (
    df["Status"]
    .value_counts()
    .reindex(status_order, fill_value=0)
)

total_material = len(df)

# ==========================================
# 6. HELPER FUNCTIONS
# ==========================================

def numeric_value(row, column):
    if column not in row.index:
        return None

    value = pd.to_numeric(
        pd.Series([row[column]]),
        errors="coerce"
    ).iloc[0]

    return None if pd.isna(value) else float(value)


def format_number(value):
    if value is None:
        return "-"

    return f"{value:,.2f}"


def display_date(value):
    if pd.isna(value):
        return "-"

    if isinstance(value, (pd.Timestamp, datetime)):
        return value.strftime("%d %B %Y")

    return str(value)


def kpi_card(label, value, description, accent):
    st.markdown(f"""
    <div class="kpi-card"
         style="border-top:4px solid {accent};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value:,}</div>
        <div class="kpi-description">{description}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 7. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.markdown(
        '<div class="section-title">📊 Inventory Overview</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Summary of raw material inventory conditions."
    )

    # KPI CARDS
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card(
            "TOTAL MATERIALS",
            total_material,
            "Materials with classified status",
            "#2563A6"
        )

    with c2:
        kpi_card(
            "SAFE",
            int(status_count["SAFE"]),
            "No identified expiry risk",
            "#16A36A"
        )

    with c3:
        kpi_card(
            "EXPIRED RISK",
            int(status_count["EXPIRED RISK"]),
            "Requires inventory attention",
            "#DC3545"
        )

    with c4:
        kpi_card(
            "NO EXP DATA",
            int(status_count["NO EXP DATA"]),
            "Expiry information unavailable",
            "#E5A52B"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # STATUS ANALYTICS
    st.markdown(
        '<div class="section-title">Inventory Status Analytics</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        fig = go.Figure(
            data=[
                go.Pie(
                    labels=status_count.index,
                    values=status_count.values,
                    hole=0.62,
                    marker=dict(
                        colors=[
                            status_colors[s]
                            for s in status_order
                        ]
                    ),
                    textinfo="percent",
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Materials: %{value}<br>"
                        "Percentage: %{percent}"
                        "<extra></extra>"
                    )
                )
            ]
        )

        
fig.update_layout(
    title=dict(
        text="Material Status Distribution",
        font=dict(color="#172B4D", size=18)
    ),
    height=380,
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial",
        size=13,
        color="#172B4D"
    ),
    margin=dict(t=65, b=35, l=20, r=20),
    legend=dict(
        orientation="h",
        y=-0.08,
        font=dict(color="#172B4D", size=12)
    )
)

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        summary = pd.DataFrame({
            "Status": status_order,
            "Materials": [
                int(status_count[s])
                for s in status_order
            ]
        })

        fig = px.bar(
            summary,
            x="Status",
            y="Materials",
            color="Status",
            text="Materials",
            color_discrete_map=status_colors
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        
fig.update_layout(
    title=dict(
        text="Number of Materials by Status",
        font=dict(color="#172B4D", size=18)
    ),
    height=380,
    showlegend=False,
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial",
        size=13,
        color="#172B4D"
    ),
    margin=dict(t=65, b=40, l=35, r=20),
    yaxis=dict(
        title=dict(
            text="Number of Materials",
            font=dict(color="#172B4D")
        ),
        tickfont=dict(color="#475569"),
        gridcolor="#E5EAF1",
        zerolinecolor="#CBD5E1"
    ),
    xaxis=dict(
        title="",
        tickfont=dict(color="#172B4D")
    )
)

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # STATUS TABLE
    st.markdown(
        '<div class="section-title">Status Summary</div>',
        unsafe_allow_html=True
    )

    summary_table = pd.DataFrame({
        "Inventory Status": status_order,
        "Number of Materials": [
            int(status_count[s])
            for s in status_order
        ],
        "Percentage": [
            (
                status_count[s] / total_material * 100
                if total_material > 0 else 0
            )
            for s in status_order
        ]
    })

    summary_table["Percentage"] = (
        summary_table["Percentage"].map(
            lambda x: f"{x:.2f}%"
        )
    )

    st.dataframe(
        summary_table,
        hide_index=True,
        use_container_width=True
    )

# ==========================================
# 8. MATERIAL DETAIL PAGE
# ==========================================

elif page == "Material Detail":

    st.markdown(
        '<div class="section-title">📦 Material Detail</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Select a material to explore its inventory information."
    )

    material_options = (
        df[["Filter", "Description"]]
        .drop_duplicates(subset=["Filter"])
        .sort_values("Filter")
    )

    selected_code = st.selectbox(
        "Select Material Code",
        material_options["Filter"].tolist()
    )

    data = df[
        df["Filter"] == selected_code
    ].iloc[0]

    description = data["Description"]
    status = data["Status"]

    status_class = {
        "SAFE": "status-safe",
        "EXPIRED RISK": "status-risk",
        "NO EXP DATA": "status-noexp"
    }

    st.markdown(f"""
    <div class="panel">
        <div style="color:#718096;font-size:12px;">
            MATERIAL CODE
        </div>
        <h2 style="color:#172B4D;margin:5px 0;">
            {selected_code}
        </h2>
        <p style="color:#718096;margin-bottom:15px;">
            {description}
        </p>
        <span class="{status_class[status]}">
            {status}
        </span>
    </div>
    """, unsafe_allow_html=True)

    # INVENTORY INFORMATION
    st.markdown(
        '<div class="section-title">Inventory Information</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    inventory_metrics = [
        ("Available Stock", "Stock_AVA"),
        ("Safety Stock", "Safety Stock"),
        ("Maximum Stock", "Max Stock"),
        ("Average Usage / Day", "Average Usage/Hari")
    ]

    for col, (label, field) in zip(
        [c1, c2, c3, c4],
        inventory_metrics
    ):
        with col:
            value = numeric_value(data, field)

            st.metric(
                label,
                format_number(value)
            )

    # EXPIRY MONITORING
    st.markdown(
        '<div class="section-title">Expiry Monitoring</div>',
        unsafe_allow_html=True
    )

    e1, e2, e3 = st.columns(3)

    with e1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**DII Date**")
        st.write(display_date(data.get("DII Date")))
        st.markdown('</div>', unsafe_allow_html=True)

    with e2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Estimated DII**")
        st.write(display_date(data.get("DII Est")))
        st.markdown('</div>', unsafe_allow_html=True)

    with e3:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Expiry Date**")
        st.write(display_date(data.get("EXP Date")))
        st.markdown('</div>', unsafe_allow_html=True)

    # MONTHLY USAGE
    st.markdown(
        '<div class="section-title">Monthly Material Usage</div>',
        unsafe_allow_html=True
    )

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
                numeric_value(data, col) or 0
                for col in available_months
            ]
        })

        fig = px.bar(
            usage_data,
            x="Month",
            y="Usage",
            text="Usage"
        )

        fig.update_traces(
            marker_color="#3976A8",
            texttemplate="%{text:,.0f}",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            height=420,
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(t=30, b=20, l=20, r=20),
            xaxis_title="Month",
            yaxis_title="Usage",
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.warning(
            "Monthly usage columns were not found in the Excel file."
        )

# ==========================================
# 9. FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#A0AEC0;
        font-size:12px;
        padding:10px;
    ">
        INVENTORY MONITORING SYSTEM |
        Raw Material Inventory Monitoring
    </div>
    """,
    unsafe_allow_html=True
)
