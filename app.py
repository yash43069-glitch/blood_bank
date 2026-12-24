import streamlit as st
import pandas as pd
import plotly.express as px
from src.database import get_connection
from src.data_service import get_tables, get_columns, read_table, count_rows, find_table

st.set_page_config(page_title="BloodBank Analytics", page_icon="🩸", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #f4f7f8; padding: 16px; border-radius: 12px; border: 1px solid #e6ecee;}
div[data-testid="stSidebar"] {background: #102a35;}
div[data-testid="stSidebar"] * {color: #263746;}
.small-muted {color:#64748b;font-size:0.88rem;}

h1 {
    color: #F8FAFC !important;
    font-weight: 750 !important;
}

/* Section headings */
h2, h3 {
    color: #5EEAD4 !important;
    font-weight: 650 !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: #F4F7F8 !important;
    border-radius: 12px;
    padding: 18px;
}

/* KPI labels */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #64748B !important;
    font-weight: 600 !important;
}

/* KPI values */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #1E293B !important;
    font-weight: 750 !important;
}

/* Supporting descriptions */
p {
    color: #CBD5E1;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #5EEAD4 !important;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.title("🩸 BloodBank")
st.sidebar.caption("Analytics & database workspace")
page = st.sidebar.radio("NAVIGATION", ["Overview", "Inventory", "Donations", "Hospitals & Requests", "Data Explorer"])
st.sidebar.divider()
st.sidebar.caption("Connected to your existing MySQL database")

@st.cache_data(ttl=30)
def load_table(table_name):
    with get_connection() as conn:
        return read_table(conn, table_name)

def get_data():
    with get_connection() as conn:
        return get_tables(conn)

def find_df(dfs, candidates):
    for table, df in dfs.items():
        if any(c in table.lower().replace("_", " ") for c in candidates):
            return table, df
    return None, pd.DataFrame()

try:
    tables = get_data()
    if not tables:
        st.error("No tables were found in the selected database. Check DB_NAME in your .env file.")
        st.stop()
    dfs = {t: load_table(t) for t in tables}
except Exception as exc:
    st.title("🩸 BloodBank Analytics")
    st.error("Unable to connect to MySQL.")
    st.code(str(exc))
    st.markdown("""
    **Check these items:**
    1. MySQL Server is running.
    2. Your project has a `.env` file (not `.env.txt`).
    3. `DB_PASSWORD` contains your actual MySQL password.
    4. `DB_NAME` matches your database name.
    """)
    st.stop()

total_records = sum(len(df) for df in dfs.values())
donor_table, donors = find_df(dfs, ["donor"])
donation_table, donations = find_df(dfs, ["donation"])
inventory_table, inventory = find_df(dfs, ["inventory", "stock"])
request_table, requests = find_df(dfs, ["request"])
hospital_table, hospitals = find_df(dfs, ["hospital"])

st.title("Blood Bank Intelligence Dashboard")
st.caption("A unified view of donors, donations, blood inventory and hospital requests.")
st.caption(f"Database: **{__import__('os').getenv('DB_NAME', 'BloodBankDB')}**  ·  {len(tables)} tables detected")

if page == "Overview":
    st.subheader("System overview")
    cols = st.columns(4)
    metrics = [
        ("Donor records", len(donors) if donor_table else "—"),
        ("Donation records", len(donations) if donation_table else "—"),
        ("Inventory records", len(inventory) if inventory_table else "—"),
        ("Blood requests", len(requests) if request_table else "—"),
    ]
    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)
    st.divider()
    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Records by table")
        chart_df = pd.DataFrame({"Table": list(dfs.keys()), "Records": [len(df) for df in dfs.values()]})
        st.plotly_chart(px.bar(chart_df, x="Table", y="Records", color="Table"), use_container_width=True)
    with right:
        st.subheader("Database composition")
        st.plotly_chart(px.pie(chart_df, names="Table", values="Records", hole=.55), use_container_width=True)
    st.subheader("Recent data preview")
    selected = st.selectbox("Choose a table", tables, key="overview_table")
    st.dataframe(dfs[selected].head(10), use_container_width=True, hide_index=True)
    st.info("The dashboard discovers your existing tables automatically. Detailed medical and inventory metrics can be mapped once the exact column names are confirmed.")

elif page == "Inventory":
    st.subheader("Blood inventory")
    if not inventory_table:
        st.warning("Could not identify an inventory table by its name. Use Data Explorer to inspect your table names.")
    else:
        df = inventory.copy()
        st.caption(f"Source table: {inventory_table}")
        st.metric("Inventory records", len(df))
        st.dataframe(df, use_container_width=True, hide_index=True)
        blood_col = next((c for c in df.columns if "blood" in c.lower() and "group" in c.lower()), None)
        qty_col = next((c for c in df.columns if any(x in c.lower() for x in ["quantity", "units", "stock", "available"])), None)
        if blood_col and qty_col:
            grouped = df.groupby(blood_col, dropna=False)[qty_col].sum().reset_index()
            st.plotly_chart(px.bar(grouped, x=blood_col, y=qty_col, color=blood_col,
                                   title="Available quantity by blood group"), use_container_width=True)
        else:
            st.info("To generate blood-group stock charts, we need to identify the blood-group and quantity columns in this table.")

elif page == "Donations":
    st.subheader("Donor & donation analysis")
    if donor_table:
        st.metric("Registered donor records", len(donors))
        with st.expander(f"View {donor_table}"):
            st.dataframe(donors, use_container_width=True, hide_index=True)
    else:
        st.warning("No donor table was detected.")
    if donation_table:
        st.metric("Donation records", len(donations))
        with st.expander(f"View {donation_table}"):
            st.dataframe(donations, use_container_width=True, hide_index=True)
        date_col = next((c for c in donations.columns if "date" in c.lower()), None)
        if date_col:
            dated = donations.copy()
            dated[date_col] = pd.to_datetime(dated[date_col], errors="coerce")
            trend = dated.dropna(subset=[date_col]).assign(Month=lambda x: x[date_col].dt.to_period("M").astype(str)).groupby("Month").size().reset_index(name="Donations")
            if not trend.empty:
                st.plotly_chart(px.line(trend, x="Month", y="Donations", markers=True, title="Donation trend by month"), use_container_width=True)
    else:
        st.warning("No donations table was detected.")

elif page == "Hospitals & Requests":
    st.subheader("Hospital coordination")
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Hospital records", len(hospitals) if hospital_table else "—")
        if hospital_table:
            st.dataframe(hospitals, use_container_width=True, hide_index=True)
    with c2:
        st.metric("Blood request records", len(requests) if request_table else "—")
        if request_table:
            st.dataframe(requests, use_container_width=True, hide_index=True)
            status_col = next((c for c in requests.columns if "status" in c.lower()), None)
            if status_col:
                counts = requests[status_col].fillna("Unspecified").value_counts().rename_axis("Status").reset_index(name="Requests")
                st.plotly_chart(px.pie(counts, names="Status", values="Requests", hole=.5, title="Request status distribution"), use_container_width=True)

else:
    st.subheader("Database explorer")
    st.write("Inspect table structures and preview records from your connected database.")
    selected = st.selectbox("Select table", tables)
    df = dfs[selected]
    st.markdown(f"**{len(df):,} rows** · **{len(df.columns)} columns**")
    st.dataframe(pd.DataFrame({"Column": df.columns, "Data type": [str(x) for x in df.dtypes]}), use_container_width=True, hide_index=True)
    search = st.text_input("Filter rows (search across displayed values)")
    shown = df
    if search:
        mask = df.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        shown = df[mask]
    st.dataframe(shown, use_container_width=True, hide_index=True)
    st.download_button("Download table as CSV", shown.to_csv(index=False).encode("utf-8"), file_name=f"{selected}.csv", mime="text/csv")

st.sidebar.divider()
st.sidebar.caption("Prototype • Read-only database access")
