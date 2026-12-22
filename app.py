
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from html import escape

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Inventory Monitoring System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. CUSTOM CSS
# =====================================================

st.markdown("""
<style>
    /* Main background */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #F3F6FA !important;
    }

    /* Main text */
    .stApp {
        color: #172B4D !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #172B4D !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] input {
        color: #172B4D !important;
        background-color: #FFFFFF !important;
    }

    /* Titles */
    .main-title {
        color: #172B4D !important;
        font-size: 30px;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #64748B !important;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #172B4D !important;
        font-size: 21px;
        font-weight: 750;
        margin-top: 18px;
        margin-bottom: 15px;
    }

    /* KPI cards */
    .kpi-card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #2563A6;
        box-shadow: 0 3px 10px rgba(23,43,77,0.04);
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
        color: #64748B !important;
        font-size: 11px;
        margin-top: 5px;
    }

    /* Material panel */
    .material-panel {
        background-color: #FFFFFF;
        padding: 22px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 3px 10px rgba(23,43,77,0.04);
    }

    /* Status badges */
    .status-safe {
        background-color: #DCFCE7;
        color: #15803D !important;
        padding: 7px 14px;
        border-radius: 20px;
        font-weight: 700;
        display: inline-block;
    }

    .status-risk {
        background-color: #FEE2E2;
        color: #B91C1C !important;
        padding: 7px 14px;
        border-radius: 20px;
        font-weight: 700;
        display: inline-block;
    }

    .status-noexp {
        background-color: #FEF3C7;
        color: #B45309 !important;
        padding: 7px 14px;
        border-radius: 20px;
        font-weight: 700;
        display: inline-block;
    }

    /* Streamlit metric */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 15px;
        border-radius: 12px;
    }

    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"],
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        color: #172B4D !important;
    }

    /* Selectbox */
    div[data-baseweb="select"] {
        background-color: #FFFFFF;
    }

    /* Dataframe */
    [data-testid="stDataFrame"] {
        background-color: #FFFFFF;
    }

    /* Hide default elements */
    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. CONSTANTS
# =====================================================

STATUS_ORDER = [
    "SAFE",
    "EXPIRED RISK",
    "NO EXP DATA"
]

STATUS_COLORS = {
    "SAFE": "#16A36A",
    "EXPIRED RISK": "#DC3545",
    "NO EXP DATA": "#E5A52B"
}

MONTH_COLUMNS = {
    "Usage January": "January",
    "Usage February": "February",
    "Usage March": "March",
    "Usage April": "April",
    "Usage May": "May",
    "Usage June": "June"
}


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def format_number(value):
    if value is None or pd.isna(value):
        return "-"

    return f"{value:,.2f}"


def get_numeric(row, column):
    if column not in row.index:
        return None

    value = pd.to_numeric(
        pd.Series([row[column]]),
        errors="coerce"
    ).iloc[0]

    if pd.isna(value):
        return None

    return float(value)


def format_date(value):
    if pd.isna(value):
        return "-"

    try:
        date_value = pd.to_datetime(value, errors="coerce")

        if pd.isna(date_value):
            return str(value)

        return date_value.strftime("%d %B %Y")

    except Exception:
        return str(value)


def create_kpi(label, value, description, color):
    st.markdown(f"""
    <div class="kpi-card" style="border-top-color:{color};">
        <div class="kpi-label">{escape(label)}</div>
        <div class="kpi-value">{value:,}</div>
        <div class="kpi-description">{escape(description)}</div>
    </div>
    """, unsafe_allow_html=True)


def create_chart_layout(fig, height=380):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title_font=dict(
            family="Arial",
            size=18,
            color="#172B4D"
        ),
        margin=dict(
            t=65,
            b=45,
            l=45,
            r=25
        )
    )

    fig.update_xaxes(
        tickfont=dict(color="#475569"),
        title_font=dict(color="#172B4D"),
        gridcolor="#E5EAF1"
    )

    fig.update_yaxes(
        tickfont=dict(color="#475569"),
        title_font=dict(color="#172B4D"),
        gridcolor="#E5EAF1"
    )

    return fig


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 20px 0;">
        <div style="font-size:38px;">📦</div>
        <h2 style="margin-bottom:0;color:white;">
            INVENTORY
        </h2>
        <p style="font-size:12px;color:#CBD5E1;">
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
        "Upload Master Code Excel",
        type=["xlsx"]
    )

    st.markdown("---")

    st.caption("Raw Material Inventory Monitoring")
    st.caption("Dashboard Prototype | 2026")


# =====================================================
# 6. HEADER
# =====================================================

st.markdown(
    '<div class="main-title">INVENTORY MONITORING SYSTEM</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Raw Material Inventory Monitoring Dashboard</div>',
    unsafe_allow_html=True
)


# =====================================================
# 7. LOAD DATA
# =====================================================

if uploaded_file is None:

    st.info(
        "Silakan upload file Master Code Excel melalui sidebar "
        "untuk menampilkan dashboard."
    )

    st.stop()


try:
    excel_file = pd.ExcelFile(uploaded_file)

    master_sheet = next(
        (
            sheet for sheet in excel_file.sheet_names
            if "master" in sheet.lower()
        ),
        None
    )

    if master_sheet is None:
        st.error("Sheet Master Code tidak ditemukan.")
        st.stop()

    df = pd.read_excel(
        excel_file,
        sheet_name=master_sheet
    )

except Exception as error:
    st.error(f"Gagal membaca file Excel: {error}")
    st.stop()


# =====================================================
# 8. DATA VALIDATION
# =====================================================

required_columns = [
    "Filter",
    "Description",
    "Status"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"Kolom berikut tidak ditemukan: {missing_columns}"
    )
    st.stop()


# =====================================================
# 9. DATA CLEANING
# =====================================================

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

# Remove duplicate material codes, if any
df = df.drop_duplicates(
    subset=["Filter"],
    keep="first"
)

status_count = (
    df["Status"]
    .value_counts()
    .reindex(STATUS_ORDER, fill_value=0)
)

total_material = len(df)


# =====================================================
# 10. DETERMINE JULY COLUMN
# =====================================================

# Prioritize the actual column name for Excel column V.
# If the header is different, use position V (index 21).

if "Forecast Usage Juli" in df.columns:
    july_column = "Forecast Usage Juli"

elif len(df.columns) > 21:
    july_column = df.columns[21]

else:
    july_column = None


# =====================================================
# 11. OVERVIEW PAGE
# =====================================================

if page == "Overview":

    st.markdown(
        '<div class="section-title">📊 Inventory Overview</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Summary of raw material inventory conditions."
    )

    # KPI CARDS
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        create_kpi(
            "TOTAL MATERIALS",
            total_material,
            "Materials with classified status",
            "#2563A6"
        )

    with col2:
        create_kpi(
            "SAFE",
            int(status_count["SAFE"]),
            "No identified expiry risk",
            "#16A36A"
        )

    with col3:
        create_kpi(
            "EXPIRED RISK",
            int(status_count["EXPIRED RISK"]),
            "Requires inventory attention",
            "#DC3545"
        )

    with col4:
        create_kpi(
            "NO EXP DATA",
            int(status_count["NO EXP DATA"]),
            "Expiry information unavailable",
            "#E5A52B"
        )

    st.markdown("")

    # ---------------------------------------------
    # STATUS ANALYTICS
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Inventory Status Analytics</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    # DONUT CHART
    with left:

        fig_donut = go.Figure(
            data=[
                go.Pie(
                    labels=STATUS_ORDER,
                    values=[
                        int(status_count[s])
                        for s in STATUS_ORDER
                    ],
                    hole=0.62,
                    marker=dict(
                        colors=[
                            STATUS_COLORS[s]
                            for s in STATUS_ORDER
                        ]
                    ),
                    textinfo="percent",
                    textfont=dict(
                        color="#FFFFFF",
                        size=13
                    ),
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Materials: %{value}<br>"
                        "Percentage: %{percent}"
                        "<extra></extra>"
                    )
                )
            ]
        )

        fig_donut.update_layout(
            title=dict(
                text="Material Status Distribution",
                font=dict(
                    color="#172B4D",
                    size=18
                )
            ),
            template="plotly_white",
            height=390,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                color="#172B4D",
                size=13
            ),
            margin=dict(t=65, b=55, l=20, r=20),
            legend=dict(
                orientation="h",
                y=-0.08,
                font=dict(
                    color="#172B4D",
                    size=11
                )
            )
        )

        st.plotly_chart(
            fig_donut,
            use_container_width=True
        )

    # BAR CHART
    with right:

        status_summary = pd.DataFrame({
            "Status": STATUS_ORDER,
            "Materials": [
                int(status_count[s])
                for s in STATUS_ORDER
            ]
        })

        fig_bar = px.bar(
            status_summary,
            x="Status",
            y="Materials",
            color="Status",
            text="Materials",
            color_discrete_map=STATUS_COLORS
        )

        fig_bar.update_traces(
            textposition="outside",
            textfont=dict(
                color="#172B4D",
                size=13
            ),
            cliponaxis=False
        )

        fig_bar.update_layout(
            title=dict(
                text="Number of Materials by Status",
                font=dict(
                    color="#172B4D",
                    size=18
                )
            ),
            showlegend=False,
            template="plotly_white",
            height=390,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                color="#172B4D",
                size=13
            ),
            margin=dict(t=65, b=45, l=35, r=25),
            xaxis=dict(
                title="",
                tickfont=dict(color="#172B4D"),
                showgrid=False
            ),
            yaxis=dict(
                title="Number of Materials",
                tickfont=dict(color="#475569"),
                title_font=dict(color="#172B4D"),
                gridcolor="#E5EAF1",
                rangemode="tozero"
            )
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )

    # ---------------------------------------------
    # STATUS SUMMARY TABLE
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Status Summary</div>',
        unsafe_allow_html=True
    )

    summary_table = pd.DataFrame({
        "Inventory Status": STATUS_ORDER,
        "Number of Materials": [
            int(status_count[s])
            for s in STATUS_ORDER
        ],
        "Percentage": [
            (
                status_count[s] / total_material * 100
                if total_material > 0 else 0
            )
            for s in STATUS_ORDER
        ]
    })

    summary_table["Percentage"] = (
        summary_table["Percentage"].map(
            lambda value: f"{value:.2f}%"
        )
    )

    st.dataframe(
        summary_table,
        hide_index=True,
        use_container_width=True
    )

    # ---------------------------------------------
    # MONTHLY MATERIAL USAGE
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Monthly Material Usage</div>',
        unsafe_allow_html=True
    )

    monthly_columns = dict(MONTH_COLUMNS)

    if july_column is not None:
        monthly_columns[july_column] = "July"

    available_columns = {
        column: month
        for column, month in monthly_columns.items()
        if column in df.columns
    }

    if available_columns:

        monthly_values = []

        for column, month in available_columns.items():

            values = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            monthly_values.append({
                "Month": month,
                "Usage": values.sum(skipna=True)
            })

        monthly_df = pd.DataFrame(monthly_values)

        month_order = [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July"
        ]

        monthly_df["Month"] = pd.Categorical(
            monthly_df["Month"],
            categories=month_order,
            ordered=True
        )

        monthly_df = monthly_df.sort_values("Month")

        fig_usage = px.bar(
            monthly_df,
            x="Month",
            y="Usage",
            text="Usage"
        )

        fig_usage.update_traces(
            marker_color="#3976A8",
            texttemplate="%{text:,.0f}",
            textposition="outside",
            textfont=dict(
                color="#172B4D",
                size=12
            ),
            cliponaxis=False
        )

        fig_usage.update_layout(
            title=dict(
                text="Monthly Material Usage",
                font=dict(
                    color="#172B4D",
                    size=18
                )
            ),
            template="plotly_white",
            height=420,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                color="#172B4D",
                size=13
            ),
            margin=dict(t=65, b=45, l=45, r=25),
            showlegend=False,
            xaxis=dict(
                title="Month",
                tickfont=dict(color="#475569"),
                title_font=dict(color="#172B4D"),
                showgrid=False
            ),
            yaxis=dict(
                title="Usage",
                tickfont=dict(color="#475569"),
                title_font=dict(color="#172B4D"),
                gridcolor="#E5EAF1",
                rangemode="tozero"
            )
        )

        st.plotly_chart(
            fig_usage,
            use_container_width=True
        )

    else:
        st.warning(
            "Kolom penggunaan bulanan tidak ditemukan."
        )


# =====================================================
# 12. MATERIAL DETAIL PAGE
# =====================================================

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

    selected_data = df[
        df["Filter"] == selected_code
    ].iloc[0]

    description = escape(str(selected_data["Description"]))
    status = selected_data["Status"]

    status_class = {
        "SAFE": "status-safe",
        "EXPIRED RISK": "status-risk",
        "NO EXP DATA": "status-noexp"
    }

    # MATERIAL IDENTITY
    st.markdown(f"""
    <div class="material-panel">
        <div style="color:#64748B;font-size:12px;">
            MATERIAL CODE
        </div>
        <h2 style="color:#172B4D;margin:5px 0;">
            {escape(str(selected_code))}
        </h2>
        <p style="color:#64748B;margin-bottom:15px;">
            {description}
        </p>
        <span class="{status_class[status]}">
            {status}
        </span>
    </div>
    """, unsafe_allow_html=True)

    # ---------------------------------------------
    # INVENTORY INFORMATION
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Inventory Information</div>',
        unsafe_allow_html=True
    )

    metric_columns = [
        ("Available Stock", "Stock_AVA"),
        ("Safety Stock", "Safety Stock"),
        ("Maximum Stock", "Max Stock"),
        ("Average Usage / Day", "Average Usage/Hari")
    ]

    metric_cols = st.columns(4)

    for col, (label, field) in zip(
        metric_cols,
        metric_columns
    ):

        with col:

            value = get_numeric(
                selected_data,
                field
            )

            st.metric(
                label,
                format_number(value)
            )

    # ---------------------------------------------
    # EXPIRY MONITORING
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Expiry Monitoring</div>',
        unsafe_allow_html=True
    )

    expiry_columns = st.columns(3)

    expiry_fields = [
        ("DII Date", "DII Date"),
        ("Estimated DII", "DII Est"),
        ("Expiry Date", "EXP Date")
    ]

    for col, (label, field) in zip(
        expiry_columns,
        expiry_fields
    ):

        with col:

            value = selected_data.get(field)

            st.markdown(f"""
            <div class="material-panel">
                <div style="color:#64748B;font-size:12px;">
                    {escape(label)}
                </div>
                <h4 style="color:#172B4D;margin-top:10px;">
                    {escape(format_date(value))}
                </h4>
            </div>
            """, unsafe_allow_html=True)

    # ---------------------------------------------
    # MONTHLY USAGE DETAIL
    # ---------------------------------------------

    st.markdown(
        '<div class="section-title">Monthly Material Usage</div>',
        unsafe_allow_html=True
    )

    detail_month_columns = dict(MONTH_COLUMNS)

    if july_column is not None:
        detail_month_columns[july_column] = "July"

    detail_available = {
        column: month
        for column, month in detail_month_columns.items()
        if column in df.columns
    }

    if detail_available:

        detail_usage = pd.DataFrame({
            "Month": list(detail_available.values()),
            "Usage": [
                get_numeric(selected_data, column) or 0
                for column in detail_available
            ]
        })

        fig_detail = px.bar(
            detail_usage,
            x="Month",
            y="Usage",
            text="Usage"
        )

        fig_detail.update_traces(
            marker_color="#3976A8",
            texttemplate="%{text:,.0f}",
            textposition="outside",
            textfont=dict(
                color="#172B4D",
                size=12
            ),
            cliponaxis=False
        )

        fig_detail.update_layout(
            title=dict(
                text="Monthly Material Usage",
                font=dict(
                    color="#172B4D",
                    size=18
                )
            ),
            template="plotly_white",
            height=420,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                color="#172B4D",
                size=13
            ),
            margin=dict(t=65, b=45, l=45, r=25),
            showlegend=False,
            xaxis=dict(
                title="Month",
                tickfont=dict(color="#475569"),
                title_font=dict(color="#172B4D"),
                showgrid=False
            ),
            yaxis=dict(
                title="Usage",
                tickfont=dict(color="#475569"),
                title_font=dict(color="#172B4D"),
                gridcolor="#E5EAF1",
                rangemode="tozero"
            )
        )

        st.plotly_chart(
            fig_detail,
            use_container_width=True
        )

    else:
        st.warning(
            "Kolom penggunaan bulanan tidak ditemukan."
        )


# =====================================================
# 13. FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    color:#64748B;
    font-size:12px;
    padding:12px;
">
    INVENTORY MONITORING SYSTEM |
    Raw Material Inventory Monitoring
</div>
""", unsafe_allow_html=True)
