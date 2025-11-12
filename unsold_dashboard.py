import os
import sys
from io import StringIO

# --- CHECK IF RUNNING WITH STREAMLIT ---
# Streamlit apps must be run with 'streamlit run', not directly with Python
# Check if we're running in bare mode (without streamlit run) BEFORE importing streamlit
if __name__ == "__main__":
    # Temporarily suppress stderr to hide Streamlit warnings during check
    old_stderr = sys.stderr
    sys.stderr = StringIO()
    try:
        # Try to get the script run context - this only exists when running with streamlit run
        import streamlit as st
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
        if ctx is None:
            raise RuntimeError("No script run context")
        # If we got here, we're running properly - restore stderr and continue
        sys.stderr = old_stderr
        del st  # Remove the temporary import
    except (ImportError, RuntimeError, AttributeError):
        # Restore stderr before showing error message
        sys.stderr = old_stderr
        # We're running in bare mode - show helpful message and exit
        print("\n" + "="*70)
        print("⚠️  ERROR: This Streamlit app must be run with 'streamlit run'")
        print("="*70)
        print("\nTo run this app, use the following command:")
        print(f"\n    streamlit run {os.path.abspath(__file__)}\n")
        print("Or from the project directory:")
        print(f"\n    streamlit run unsold_dashboard.py\n")
        print("="*70 + "\n")
        sys.exit(1)

# Now import the rest of the modules (only if we passed the check above)
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import streamlit as st
import streamlit.components.v1 as components
from auth import is_authentated, has_permission, login, get_user_email

# --- LOAD ENV VARIABLES ---
# Try Streamlit secrets first (for deployment), then .env file (for local)
DB_URL = None

# Try to get DATABASE_URL from Streamlit secrets (for deployment)
try:
    if hasattr(st, 'secrets'):
        # Accessing st.secrets may raise StreamlitSecretNotFoundError if no secrets file exists
        # Using get() method is safer than checking membership with 'in'
        DB_URL = st.secrets.get("DATABASE_URL", None)
except Exception:
    # If secrets file doesn't exist or any other error occurs, DB_URL remains None
    DB_URL = None

# Fall back to .env file if secrets not available
if not DB_URL:
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path)
    DB_URL = os.getenv("DATABASE_URL")

# Create engine with connection pooling and retry settings
@st.cache_resource
def get_engine():
    if not DB_URL:
        st.error("❌ DATABASE_URL not found.")
        st.info("""
        **For Local Development:**
        - Create a `.env` file with `DATABASE_URL=your_connection_string`
        
        **For Streamlit Cloud Deployment:**
        - Go to your app settings → Secrets
        - Add: `DATABASE_URL = "your_connection_string"`
        """)
        st.stop()
    
    # Set SSL mode for AWS RDS connections
    connect_args = {"connect_timeout": 30}  # Increased timeout for deployment
    if DB_URL and "rds.amazonaws.com" in DB_URL:
        connect_args["sslmode"] = "require"
    
    return create_engine(
        DB_URL,
        pool_pre_ping=True,  # Verify connections before using
        pool_recycle=3600,   # Recycle connections after 1 hour
        pool_size=5,         # Connection pool size
        max_overflow=10,     # Max overflow connections
        connect_args=connect_args
    )

# --- PAGE CONFIG ---
st.set_page_config(page_title="Unsold Crude Cargoes (Stats)", layout="wide")

# --- AUTHENTICATION ---
if not is_authentated():
    login()
    st.stop()
elif not has_permission("unsold:access"):
    st.error("You don't have permission to access this application.")
    st.info("Please contact your administrator to request access.")
    st.stop()

# Add CSS for better PDF printing
st.markdown("""
<style>
    @media print {
        /* Hide sidebar when printing */
        section[data-testid="stSidebar"],
        .css-1d391kg,
        [data-testid="stSidebar"] {
            display: none !important;
        }
        
        /* Hide Streamlit elements that shouldn't be in PDF */
        .stDeployButton, 
        .stHeader,
        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {
            display: none !important;
        }
        
        /* Ensure full width for print */
        .main .block-container {
            max-width: 100% !important;
            padding: 1rem !important;
        }
        
        /* White background for print */
        body {
            background: white !important;
        }
        
        /* Ensure text is visible */
        * {
            color: black !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- USER INFO (if authenticated) ---
user_email = get_user_email()
if user_email:
    st.sidebar.markdown(f"**Logged in as:** {user_email}")

# --- FILTERS ---
st.sidebar.header("⚙️ Filters")
GRADE_OPTIONS = {
    "Mexico Crude": 2865, "Syrian Crude": 3282, "Middle East": 1848,
    "Arab": 1092, "Basrah": 1176, "Iran": 2625, "Kuwait Crude": 2876,
    "Qatar Crude": 2877, "UAE Crude": 2879, "Canada Crude": 1276,
    "Western Canada Heavy Crude": 1278, "TMX Canada": 3153,
    "United States Crude": 2336, "US Light Sweet": 2354,
    "Libya Crude": 2884, "Dar/Nile Crude": 3120,
    "Norway Crude": 2881, "UK Crude": 2880,
    "Western Russia Crude": 2875, "South America": 2200,
    "Argentina Crude": 2861, "Brazil Crude": 2863,
    "Colombia Crude": 2864, "Ecuador Crude": 2915,
    "Guyana Crude": 2937, "Venezuela Crude": 2750,
    "Western Africa": 2388, "Eastern Russia Crude": 2874,
    "Angola Crude": 2882, "Gabon Crude": 2883,
    "Nigeria Crude": 2887, "Ghana Crude": 3114,
    "Republic of the Congo Crude": 3115, "Cameroon Crude": 3116,
    "Cote d'Ivoire Crude": 3117, "Equatorial Guinea Crude": 3118,
    "CPC Blend": 1360
}
selected_grade = st.sidebar.selectbox("Crude Grade", options=list(GRADE_OPTIONS.keys()),
                                      index=list(GRADE_OPTIONS.keys()).index("Nigeria Crude") if "Nigeria Crude" in GRADE_OPTIONS else 0)
ancestor_id = GRADE_OPTIONS[selected_grade]
date_start = st.sidebar.date_input("Date Loaded Start", pd.to_datetime("2025-01-01"))
date_end   = st.sidebar.date_input("Date Loaded End",   pd.to_datetime("2025-10-31"))
snapshot_date = st.sidebar.date_input("Snapshot Date", pd.to_datetime("today"))

# PDF Download Button
with st.sidebar.expander("🖨️ Download as PDF"):
    st.markdown("""
    **To download as PDF:**
    1. Click the button below
    2. Use your browser's print dialog (Ctrl+P / Cmd+P)
    3. Select "Save as PDF" as the destination
    """)
    if st.button("🖨️ Open Print Dialog"):
        components.html("""
        <script>
            window.print();
        </script>
        """, height=0)

if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

# --- MAIN TITLE ---
st.title("🛢️ Unsold Crude Cargoes (Stats)")
st.markdown("*Tracks daily and cumulative unsold crude volumes by grade, using Kpler vessel and position data*")

# --- LOAD DATA (DB + cache fallback) ---
@st.cache_data(ttl=3600)
def load_data(ancestor_id, date_start, date_end):
    engine = get_engine()
    try:
        with engine.connect() as conn:
            query = text("""
                WITH product_descendants AS (
    SELECT DISTINCT descendant_id AS product_id
    FROM product_graph_flatten
    WHERE ancestor_id = :ancestor_id
),
valid_vessels AS (
    SELECT id AS vessel_id, name AS vessel_name
    FROM vessel
    WHERE dead_weight > 80000
),
loaded_cargoes AS (
    SELECT
        pc.id AS load_portcall_id,
        pc.vessel_id,
        vv.vessel_name,
        CAST(pc.end_utc AS DATE) AS date_loaded,
        ROUND(pc.volume * 6.2898) AS volume_bbls,
        p.name AS grade,
        dis_pc.end_utc::date AS discharge_date,
        dis_pc.source_eta AS discharge_source_eta
    FROM port_call pc
    JOIN cargo c ON c.port_call_id = pc.id
    JOIN product p ON p.id = c.product_id
    JOIN product_descendants pd ON p.id = pd.product_id
    JOIN valid_vessels vv ON pc.vessel_id = vv.vessel_id
    LEFT JOIN voyage v ON pc.voyage_id = v.id
    LEFT JOIN LATERAL (
        SELECT end_utc, source_eta
        FROM port_call dis
        WHERE dis.voyage_id = v.id
          AND dis.volume < 0
        ORDER BY dis.end_utc DESC
        LIMIT 1
    ) dis_pc ON TRUE
    WHERE pc.volume > 0
      AND pc.cancelled = false
      AND CAST(pc.end_utc AS DATE)
          BETWEEN :date_loaded_start AND :date_loaded_end
),
for_orders_flagged AS (
    SELECT
        lc.date_loaded,
        lc.vessel_name,
        lc.grade,
        lc.volume_bbls,
        lc.discharge_date,
        lc.discharge_source_eta,
        fop.date_reported AS for_orders_date,
        fop.destination_text AS for_orders_destination,
        fs.date_sold,
        fs.sold_destination,
        CASE 
            WHEN fs.date_sold IS NOT NULL THEN (fs.date_sold - fop.date_reported)
            ELSE (CURRENT_DATE - fop.date_reported)
        END AS days_to_sold
    FROM loaded_cargoes lc
    CROSS JOIN LATERAL (
        SELECT 
            MIN(ps.received_time_utc::date) AS date_reported,
            MIN(ps.destination) AS destination_text
        FROM position_snapshot_v2 ps
        WHERE ps.vessel_id = lc.vessel_id
          AND ps.destination ~* '(for[ .-]*order|for[ .-]*orders|tbn|tbc|unfix|unsold|fix)'
          AND ps.received_time_utc::date BETWEEN lc.date_loaded + INTERVAL '3 days'
                                             AND COALESCE(lc.discharge_date, lc.date_loaded + INTERVAL '25 days')
    ) fop
    LEFT JOIN LATERAL (
        -- Check for "for orders" signals BEFORE loading
        -- Get the destination text from the most recent "for orders" signal before loading
        SELECT 
            ps.destination AS destination_text_before
        FROM position_snapshot_v2 ps
        WHERE ps.vessel_id = lc.vessel_id
          AND ps.destination ~* '(for[ .-]*order|for[ .-]*orders|tbn|tbc|unfix|unsold|fix)'
          AND ps.received_time_utc::date < lc.date_loaded
        ORDER BY ps.received_time_utc::date DESC
        LIMIT 1
    ) fop_before ON TRUE
    LEFT JOIN LATERAL (
        SELECT 
            MIN(ps.received_time_utc::date) AS date_sold,
            MIN(ps.destination) AS sold_destination
        FROM position_snapshot_v2 ps
        WHERE ps.vessel_id = lc.vessel_id
          AND ps.received_time_utc::date > fop.date_reported
          AND ps.destination !~* '(for[ .-]*order|for[ .-]*orders|tbn|tbc|unfix|unsold|fix)'
    ) fs ON TRUE
    WHERE (
        (lc.discharge_date IS NULL OR lc.discharge_date > fop.date_reported)
        AND (
            (fs.date_sold IS NOT NULL AND (fs.date_sold - fop.date_reported) > 6)
            OR (fs.date_sold IS NULL AND (CURRENT_DATE - fop.date_reported) > 6)
        )
        -- Exclude cargoes where "for orders" destination is a known location (unless China-related)
        AND NOT (
            fop.destination_text !~* 'china|chinese|qingdao|dalian|ningbo|tianjin|zhoushan|yantai|beihai|quanzhou|shenzhen|zhuhai|shantou|fangcheng|fangchenggang'
            AND (
                fop.destination_text ~* 'NLRTM.*FOR.*ORDER'
                OR fop.destination_text ~* 'LE HAVRE.*FOR.*ORDER'
                OR fop.destination_text ~* 'ROTTERDAM.*FOR.*ORDER'
                OR fop.destination_text ~* 'ANTWERP.*FOR.*ORDER'
                OR fop.destination_text ~* 'GENOA.*FOR.*ORDER'
                OR fop.destination_text ~* 'HOUSTON.*FOR.*ORDER'
                OR fop.destination_text ~* 'TEXAS.*FOR.*ORDER'
                OR fop.destination_text ~* 'CORPUS.*FOR.*ORDER'
                OR fop.destination_text ~* 'NEW ORLEANS.*FOR.*ORDER'
                OR fop.destination_text ~* 'GIBRALTAR.*FOR.*ORDER'
                OR fop.destination_text ~* 'FOS.*FOR.*ORDER'
                OR fop.destination_text ~* 'LAVERA.*FOR.*ORDER'
                OR fop.destination_text ~* 'MILFORD.*FOR.*ORDER'
                OR fop.destination_text ~* 'FELIXSTOWE.*FOR.*ORDER'
            )
        )
        -- Exclude cases where the "for orders" signal after loading matches one before loading
        AND (
            fop_before.destination_text_before IS NULL 
            OR fop.destination_text != fop_before.destination_text_before
        )
    )
)
SELECT *
FROM for_orders_flagged
WHERE (
    -- Still unsold if no discharge or if discharge occurs after for_orders_date
    (discharge_date IS NULL OR discharge_date > for_orders_date)
    -- And exclude if discharge source_eta is anything but Forecast (means sold)
    AND (discharge_source_eta IS NULL OR discharge_source_eta = 'Forecast')
)
ORDER BY date_loaded;
            """)
            df = pd.read_sql_query(query, conn, params={
                "ancestor_id": ancestor_id,
                "date_loaded_start": date_start,
                "date_loaded_end": date_end
            })
            return df
    except Exception as e:
        st.error(f"❌ Database connection error: {str(e)}")
        st.info("💡 Please check your network connection and database credentials.")
        return pd.DataFrame(columns=['date_loaded', 'vessel_name', 'grade', 'volume_bbls', 'for_orders_date', 'date_sold', 'days_to_sold', 'discharge_date'])

df = load_data(ancestor_id, date_start, date_end)

# --- VALIDATION ---
if df.empty or not all(col in df.columns for col in ['date_loaded', 'vessel_name', 'grade', 'volume_bbls']):
    st.warning("⚠️ No results found for selected parameters or database unreachable.")
    st.stop()

# --- CLEANUP & SNAPSHOT FILTERING ---
df["date_loaded"]      = pd.to_datetime(df["date_loaded"])
df["for_orders_date"]  = pd.to_datetime(df["for_orders_date"])
df["date_sold"]        = pd.to_datetime(df["date_sold"], errors='coerce')
df["discharge_date"]   = pd.to_datetime(df["discharge_date"], errors='coerce')
snapshot_dt            = pd.to_datetime(snapshot_date)

df["unsold_at_snapshot"] = (
    (df["for_orders_date"] <= snapshot_dt) &
    ((df["date_sold"].isna()) | (df["date_sold"] > snapshot_dt)) &
    ((df["discharge_date"].isna()) | (df["discharge_date"] > snapshot_dt))
)

df_snapshot = df[df["unsold_at_snapshot"]].copy()
df_snapshot["month"] = df_snapshot["for_orders_date"].dt.to_period("M").dt.to_timestamp()

# --- SUMMARY METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric("🔴 Total Unsold Cargoes", f"{df_snapshot['vessel_name'].nunique():,}")
col2.metric("Total Unsold Volume", f"{df_snapshot['volume_bbls'].sum()/1e6:.2f} Mbbls")
col3.metric("Avg Days to Sold", f"{df_snapshot['days_to_sold'].mean():.1f}")

# --- DETAILED TABLE ---
st.subheader("📋 Detailed Unsold Cargo Information")
display_df = df_snapshot.copy()
display_df["Volume (Mbbls)"] = (display_df["volume_bbls"] / 1e6).round(2)
display_df["Date Loaded"]     = display_df["date_loaded"].dt.strftime("%Y-%m-%d")
display_df["For Orders Date"] = display_df["for_orders_date"].dt.strftime("%Y-%m-%d")
display_df["Date Sold"]       = display_df.apply(
    lambda r: "Still Unsold" if (pd.isna(r["date_sold"]) or (r["date_sold"] > snapshot_dt)) else r["date_sold"].strftime("%Y-%m-%d"),
    axis=1
)
display_df["Status"] = display_df.apply(
    lambda r: "🔴 Still Unsold" if (pd.isna(r["date_sold"]) or (r["date_sold"] > snapshot_dt)) else "✅ Sold",
    axis=1
)
display_df["Days to Sold"] = display_df["days_to_sold"].round(1)

# Sort by date_loaded ascending
display_df = display_df.sort_values("date_loaded", ascending=True)

# Select and order columns for display
columns_to_show = ["Status", "vessel_name", "grade", "Date Loaded", "Volume (Mbbls)", "For Orders Date", "Date Sold", "Days to Sold"]
st.download_button(label="📥 Download Snapshot as CSV",
                   data=display_df[columns_to_show].to_csv(index=False),
                   file_name=f"unsold_snapshot_{snapshot_date}_{date_start}_{date_end}.csv",
                   mime="text/csv")
try:
    # Try using column_config for newer Streamlit versions
    st.dataframe(
        display_df[columns_to_show],
        width='stretch',
        hide_index=True,
        column_config={
            "vessel_name": st.column_config.TextColumn("Vessel Name", width="medium"),
            "grade": st.column_config.TextColumn("Crude Grade", width="small"),
            "Date Loaded": st.column_config.DateColumn("Date Loaded", format="YYYY-MM-DD", width="small"),
            "Volume (Mbbls)": st.column_config.NumberColumn("Volume (Mbbls)", format="%.2f", width="small"),
            "For Orders Date": st.column_config.DateColumn("For Orders Date", format="YYYY-MM-DD", width="small"),
            "Date Sold": st.column_config.TextColumn("Date Sold", width="small"),
            "Days to Sold": st.column_config.NumberColumn("Days to Sold", format="%.1f", width="small"),
        }
    )
except:
    # Fallback for older Streamlit versions
    st.dataframe(display_df[columns_to_show], width='stretch', hide_index=True)

# --- CHARTS SECTION ---
st.subheader("📊 Unsold Cargo Trends (as of Snapshot Date)")
def calc_unsold_evolution(df_in, start, end):
    start = pd.to_datetime(start)
    end   = pd.to_datetime(end)
    freq = 'D' if (end - start).days <= 90 else 'W'
    date_range = pd.date_range(start=start, end=end, freq=freq)
    records = []
    for d in date_range:
        unsold = df_in[
            (df_in["for_orders_date"] <= d) &
            ((df_in["date_sold"].isna()) | (df_in["date_sold"] > d)) &
            ((df_in["discharge_date"].isna()) | (df_in["discharge_date"] > d))
        ]
        records.append({"date": d, "unsold_vessels": unsold["vessel_name"].nunique()})
    return pd.DataFrame(records)

# --- EVOLUTION CHART (Unsold Vessels) ---
evo_df = calc_unsold_evolution(df, date_start, date_end)
fig_evo = px.area(evo_df, x="date", y="unsold_vessels",
                  title="Number of Unsold Vessels Over Time (Based on Date Range)",
                  labels={"unsold_vessels": "Unsold Vessels", "date": "Date"},
                  template="plotly_dark")
fig_evo.update_traces(fill='tozeroy', line_color='red', marker_color='red')
# Update labels to show only every 2 weeks AND when number changes (excluding 0)
prev_val = None
last_label_date = None
for i, val in enumerate(evo_df['unsold_vessels']):
    current_date = evo_df.iloc[i]['date']
    should_label = False
    
    # Check if number changed and is > 0
    if val > 0 and (prev_val is None or val != prev_val):
        # Check if 2 weeks have passed since last label (or this is the first)
        if last_label_date is None or (current_date - last_label_date).days >= 14:
            should_label = True
    
    if should_label:
        fig_evo.add_annotation(
            x=current_date,
            y=val,
            text=str(int(val)),
            showarrow=False,
            font=dict(color='white', size=12, family='Arial Black'),
            bgcolor='rgba(0,0,0,0.5)',
            bordercolor='white',
            borderwidth=1,
            borderpad=3
        )
        last_label_date = current_date
    
    prev_val = val

# Add last point label if > 0 and it's been 2 weeks since last label
if len(evo_df) > 0 and evo_df.iloc[-1]['unsold_vessels'] > 0:
    last_date = evo_df.iloc[-1]['date']
    last_val = evo_df.iloc[-1]['unsold_vessels']
    if last_label_date is None or (last_date - last_label_date).days >= 14:
        # Check if last value is different from previous to avoid duplicate
        if len(evo_df) > 1:
            prev_last_val = evo_df.iloc[-2]['unsold_vessels']
            if last_val != prev_last_val:
                fig_evo.add_annotation(
                    x=last_date,
                    y=last_val,
                    text=str(int(last_val)),
                    showarrow=False,
                    font=dict(color='white', size=12, family='Arial Black'),
                    bgcolor='rgba(0,0,0,0.5)',
                    bordercolor='white',
                    borderwidth=1,
                    borderpad=3
                )
        else:
            # Only one data point, show label
            fig_evo.add_annotation(
                x=last_date,
                y=last_val,
                text=str(int(last_val)),
                showarrow=False,
                font=dict(color='white', size=12, family='Arial Black'),
                bgcolor='rgba(0,0,0,0.5)',
                bordercolor='white',
                borderwidth=1,
                borderpad=3
            )
fig_evo.update_layout(
    title_font=dict(color='white', size=16, family='Arial Black'),
    xaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    yaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    xaxis_tickfont=dict(color='white', size=12),
    yaxis_tickfont=dict(color='white', size=12)
)
st.plotly_chart(fig_evo, width='stretch')

# --- CUMULATIVE VOLUME CHART ---
def calc_volume_evolution(df_in, start, end, snapshot_dt):
    start = pd.to_datetime(start)
    end   = pd.to_datetime(end)
    freq  = 'D' if (end - start).days <= 90 else 'W'
    date_range = pd.date_range(start=start, end=end, freq=freq)
    recs = []
    for d in date_range:
        # df_in is already filtered by snapshot date, just filter by date range
        unsold_vol = df_in[
            (df_in["for_orders_date"] <= d)
        ]["volume_bbls"].sum()
        recs.append({"date": d, "unsold_volume_bbls": unsold_vol})
    vol_df = pd.DataFrame(recs)
    vol_df["volume_mbbls"] = vol_df["unsold_volume_bbls"] / 1e6
    return vol_df

vol_df = calc_volume_evolution(df_snapshot, date_start, date_end, snapshot_dt)
fig_vol = px.area(vol_df, x="date", y="volume_mbbls",
                  title="Cumulative Unsold Cargo Volume Over Time (as of Snapshot Date)",
                  labels={"volume_mbbls": "Unsold Volume (Mbbls)", "date": "Date"},
                  template="plotly_dark")
fig_vol.update_traces(fill='tozeroy', line_color='steelblue', marker_color='steelblue')
fig_vol.update_layout(
    title_font=dict(color='white', size=16, family='Arial Black'),
    xaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    yaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    xaxis_tickfont=dict(color='white', size=12),
    yaxis_tickfont=dict(color='white', size=12)
)
st.plotly_chart(fig_vol, width='stretch')

# --- MONTHLY STACKED BAR BY GRADE + Vessel Count Labels ---
monthly = df_snapshot.groupby(["month", "grade"]).agg(
    volume_bbls=('volume_bbls', 'sum'),
    vessel_count=('vessel_name', pd.Series.nunique)
).reset_index()
top_grades = monthly.groupby("grade")["volume_bbls"].sum().nlargest(8).index.tolist()
monthly['grade_grouped'] = monthly['grade'].apply(lambda x: x if x in top_grades else 'Others')
monthly_grouped = monthly.groupby(["month", "grade_grouped"]).agg(volume_bbls=('volume_bbls','sum')).reset_index()
totals_vessels = df_snapshot.groupby("month")["vessel_name"].nunique().reset_index(name="total_vessels")
totals_vol = monthly_grouped.groupby("month")["volume_bbls"].sum().reset_index(name="total_volume")
monthly_summary = totals_vol.merge(totals_vessels, on="month")
monthly_summary["total_volume_mbbls"] = monthly_summary["total_volume"] / 1e6
grade_order = top_grades + ['Others']
monthly_grouped['grade_grouped'] = pd.Categorical(monthly_grouped['grade_grouped'], categories=grade_order, ordered=True)
monthly_grouped = monthly_grouped.sort_values(["month", "grade_grouped"])
monthly_grouped["volume_mbbls"] = monthly_grouped["volume_bbls"] / 1e6
colors = ['#1f77b4','#2ca02c','#9467bd','#8c564b','#e377c2','#7f7f7f','#bcbd22','#17becf','#aec7e8']
fig_bar = px.bar(monthly_grouped, x="month", y="volume_mbbls", color="grade_grouped",
                 title="Monthly Unsold Crude Volumes by Grade (Top 8 + Others) - as of Snapshot Date",
                 labels={"volume_mbbls": "Volume (Mbbls)", "month": "Month", "grade_grouped": "Grade"},
                 color_discrete_sequence=colors)
fig_bar.update_layout(
    barmode="stack", 
    template="plotly_dark", 
    height=500,
    xaxis_tickangle=45,
    xaxis_tickformat="%b %Y",
    xaxis_dtick="M1",
    title_font=dict(color='white', size=16, family='Arial Black'),
    xaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    yaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    xaxis_tickfont=dict(color='white', size=12),
    yaxis_tickfont=dict(color='white', size=12),
    legend_font=dict(color='white', size=12, family='Arial Black')
)
for idx, row in monthly_summary.iterrows():
    fig_bar.add_annotation(
        x=row['month'],
        y=row['total_volume_mbbls'] * 1.02,
        text=f"<b>{int(row['total_vessels'])}</b>",
        showarrow=False,
        font=dict(color='#000000', size=15, family='Arial Black'),
        bgcolor='rgba(255,255,255,0.8)',
        bordercolor='#000000', borderwidth=2, borderpad=3
    )
st.plotly_chart(fig_bar, width='stretch')

# --- AVERAGE DAYS-TO-SOLD BY GRADE ---
grade_avg = df_snapshot.groupby("grade")["days_to_sold"].mean().reset_index().sort_values("days_to_sold", ascending=False)
fig_days = px.bar(grade_avg, x="grade", y="days_to_sold",
                  title="Average Days to Sold per Grade (as of Snapshot Date)",
                  labels={"days_to_sold": "Average Days", "grade": "Crude Grade"},
                  color="days_to_sold", color_continuous_scale="Viridis", template="plotly_dark")
fig_days.update_layout(
    xaxis_tickangle=45, 
    height=400,
    title_font=dict(color='white', size=16, family='Arial Black'),
    xaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    yaxis_title_font=dict(color='white', size=14, family='Arial Black'),
    xaxis_tickfont=dict(color='white', size=12),
    yaxis_tickfont=dict(color='white', size=12)
)
st.plotly_chart(fig_days, width='stretch')
