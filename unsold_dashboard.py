import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import streamlit as st

# --- LOAD ENV VARIABLES ---
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)
DB_URL = os.getenv("DATABASE_URL")

# Create engine with connection pooling and retry settings
@st.cache_resource
def get_engine():
    if not DB_URL:
        st.error("❌ DATABASE_URL not found in .env file.")
        st.stop()
    
    # Set SSL mode for AWS RDS connections
    connect_args = {"connect_timeout": 10}
    if DB_URL and "rds.amazonaws.com" in DB_URL:
        connect_args["sslmode"] = "require"
    
    return create_engine(
        DB_URL,
        pool_pre_ping=True,  # Verify connections before using
        pool_recycle=3600,   # Recycle connections after 1 hour
        connect_args=connect_args
    )

# --- PAGE CONFIG ---
st.set_page_config(page_title="Unsold Cargo Dashboard", layout="wide")
st.title("🛢️ Unsold Crude Cargo Dashboard")

# --- GRADE MAPPING ---
GRADE_OPTIONS = {
    "Mexico Crude": 2865,
    "Syrian Crude": 3282,
    "Middle East": 1848,
    "Arab": 1092,
    "Basrah": 1176,
    "Iran": 2625,
    "Kuwait Crude": 2876,
    "Qatar Crude": 2877,
    "UAE Crude": 2879,
    "Canada Crude": 1276,
    "Western Canada Heavy Crude": 1278,
    "TMX Canada": 3153,
    "United States Crude": 2336,
    "US Light Sweet": 2354,
    "Libya Crude": 2884,
    "Dar/Nile Crude": 3120,
    "Norway Crude": 2881,
    "UK Crude": 2880,
    "Western Russia Crude": 2875,
    "South America": 2200,
    "Argentina Crude": 2861,
    "Brazil Crude": 2863,
    "Colombia Crude": 2864,
    "Ecuador Crude": 2915,
    "Guyana Crude": 2937,
    "Venezuela Crude": 2750,
    "Western Africa": 2388,
    "Eastern Russia Crude": 2874,
    "Angola Crude": 2882,
    "Gabon Crude": 2883,
    "Nigeria Crude": 2887,
    "Ghana Crude": 3114,
    "Republic of the Congo Crude": 3115,
    "Cameroon Crude": 3116,
    "Cote d'Ivoire Crude": 3117,
    "Equatorial Guinea Crude": 3118,
    "CPC Blend": 1360
}

# --- SIDEBAR FILTERS ---
st.sidebar.header("⚙️ Filters")
selected_grade = st.sidebar.selectbox(
    "Crude Grade",
    options=list(GRADE_OPTIONS.keys()),
    index=list(GRADE_OPTIONS.keys()).index("Nigeria Crude") if "Nigeria Crude" in GRADE_OPTIONS else 0
)
ancestor_id = GRADE_OPTIONS[selected_grade]
date_start = st.sidebar.date_input("Date Loaded Start", pd.to_datetime("2024-01-01"))
date_end = st.sidebar.date_input("Date Loaded End", pd.to_datetime("2025-10-31"))
snapshot_date = st.sidebar.date_input("Snapshot Date", pd.to_datetime("today"))

if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()

# --- LOAD DATA ---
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
            dis_pc.end_utc::date AS discharge_date
          FROM port_call pc
          JOIN cargo c ON c.port_call_id = pc.id
          JOIN product p ON p.id = c.product_id
          JOIN product_descendants pd ON p.id = pd.product_id
          JOIN valid_vessels vv ON pc.vessel_id = vv.vessel_id
          LEFT JOIN voyage v ON pc.voyage_id = v.id
          LEFT JOIN LATERAL (
            SELECT end_utc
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
            fop.date_reported AS for_orders_date,
            fop.destination_text AS for_orders_destination,
            fs.date_sold,
            fs.sold_destination,
            -- Calculate days: if sold, use date_sold; if still unsold, use current date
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
              AND ps.received_time_utc::date BETWEEN lc.date_loaded + INTERVAL '1 day'
                                                 AND COALESCE(lc.discharge_date, lc.date_loaded + INTERVAL '25 days')
          ) fop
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
            -- Exclude cargoes that have already been discharged before or on the for_orders_date
            (lc.discharge_date IS NULL OR lc.discharge_date > fop.date_reported)
            AND (
              -- Exclude cargoes where "for orders" includes ANY destination indicator (except China)
              -- Examples: "NLRTM FOR ORDERS" (Netherlands Rotterdam), "SG FOR ORDERS" (Singapore), etc.
              -- Only include cargoes where "for orders" appears WITHOUT a destination (except China)
              NOT (
                fop.destination_text ~* '(for[ .-]*order|for[ .-]*orders)'
                -- Check for destination indicators: port codes, country codes, location names
                AND (
                  -- Pattern: uppercase codes (2-5 letters) followed by "FOR ORDERS" or similar
                  -- Examples: "NLRTM FOR ORDERS", "SG FOR ORDERS", "RTM FOR ORDERS"
                  fop.destination_text ~* '\b[A-Z]{2,5}\s+(FOR|TBN|TBC|UNFIX|UNSOLD|FOR ORDERS|FOR ORDER)\b'
                  -- OR common port/country codes anywhere in the text (when "for orders" is present)
                  OR fop.destination_text ~* '\b(NLRTM|SGRTM|RTM|NL|SG|US|UK|FR|DE|IT|ES|BE|LAX|JFK|LHR|AMS|BRU|HAM|FRA|MXP|CPH|OSL|STO|HEL|ATH|LIS|OPO|BCN|MAD|VIE|PRG|BUD|WAW|DUB|ROT|ANT|BRE|WIL|FEL|SOU|TIL|VLIS|FLUSH|EEMS|EURO|EUROPORT|FOS|FOSUR)\b'
                  -- OR location names (full list)
                  OR fop.destination_text ~* '(le[ .-]*havre|rotterdam|singapore|antwerp|hamburg|amsterdam|felixstowe|southampton|marseille|genoa|dubai|houston|los[ .-]*angeles|new[ .-]*york|toulon|fos|valdez|venice|trieste|naples|constantza|odessa|novorossiysk|izmir|mersin|istanbul|kharg|bandar[ .-]*abbas|basra|port[ .-]*said|suez|yeosu|ulsan|busan|incheon|jebel[ .-]*ali|fujairah|port[ .-]*sudan|alexandria|damietta|tema|abidjan|lagos|port[ .-]*harcourt|dar[ .-]*es[ .-]*salaam|mombasa|durban|richards[ .-]*bay|cape[ .-]*town|netherlands|belgium|germany|france|spain|italy|united[ .-]*kingdom|uk|usa|united[ .-]*states|japan|korea|south[ .-]*korea)'
                )
                -- But allow China-related destinations
                AND fop.destination_text !~* '(china|chinese|qingdao|ningbo|shanghai|tianjin|dalian|yantai|zhanjiang|tangshan|quanzhou|zhoushan|zhangjiagang|dongying|weihai|yangpu|fangcheng|guangzhou|shenzhen|hongkong|macau|macao|taiwan|cn|chn)'
              )
              AND (
                -- Include cargoes that were sold and took more than 6 days
                (fs.date_sold IS NOT NULL AND (fs.date_sold - fop.date_reported) > 6)
                OR
                -- Include cargoes that are still unsold as of today and have been unsold for more than 6 days
                -- But exclude those that have already been discharged
                (fs.date_sold IS NULL 
                 AND (CURRENT_DATE - fop.date_reported) > 6
                 AND (lc.discharge_date IS NULL OR lc.discharge_date > CURRENT_DATE))
              )
            )
          )
        )
        SELECT *
        FROM for_orders_flagged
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
        # Return empty DataFrame with expected columns structure
        return pd.DataFrame(columns=[
            'date_loaded', 'vessel_name', 'grade', 'volume_bbls', 
            'for_orders_date', 'date_sold', 'days_to_sold', 'discharge_date',
            'for_orders_destination', 'sold_destination'
        ])

# --- LOAD DATA (only when Streamlit context is available) ---
df = load_data(ancestor_id, date_start, date_end)

# Check if DataFrame is empty or missing required columns
if df.empty or not all(col in df.columns for col in ['date_loaded', 'vessel_name', 'grade', 'volume_bbls']):
    st.warning("⚠️ No results found for the selected parameters or database connection failed.")
    st.stop()

# --- CLEANUP ---
try:
    df["date_loaded"] = pd.to_datetime(df["date_loaded"])
    df["for_orders_date"] = pd.to_datetime(df["for_orders_date"])
    # Handle NULL date_sold (still unsold cargoes)
    df["date_sold"] = pd.to_datetime(df["date_sold"], errors='coerce')
    df["snapshot_date"] = df["for_orders_date"]
    df["month"] = df["snapshot_date"].dt.to_period("M").dt.to_timestamp()
    # Mark still unsold cargoes
    df["is_still_unsold"] = df["date_sold"].isna()
    
    # Filter for cargoes that were unsold at the snapshot date
    snapshot_dt = pd.to_datetime(snapshot_date)
    # Handle discharge_date if it exists
    if 'discharge_date' in df.columns:
        df["discharge_date"] = pd.to_datetime(df["discharge_date"], errors='coerce')
        df["unsold_at_snapshot"] = (
            (df["for_orders_date"] <= snapshot_dt) &  # Was marked "for orders" on or before snapshot
            (df["date_sold"].isna() | (df["date_sold"] > snapshot_dt)) &  # Not sold yet OR sold after snapshot
            (df["discharge_date"].isna() | (df["discharge_date"] > snapshot_dt))  # Not discharged yet OR discharged after snapshot
        )
    else:
        df["unsold_at_snapshot"] = (
            (df["for_orders_date"] <= snapshot_dt) &  # Was marked "for orders" on or before snapshot
            (df["date_sold"].isna() | (df["date_sold"] > snapshot_dt))  # Not sold yet OR sold after snapshot
        )
except KeyError as e:
    st.error(f"❌ Missing required column: {e}")
    st.stop()
except Exception as e:
    st.error(f"❌ Error processing data: {str(e)}")
    st.stop()

# Filter data for snapshot date
df_snapshot = df[df["unsold_at_snapshot"]].copy()

# Prepare data for display (needed for Still Unsold calculation)
# Use snapshot-filtered data for consistency
display_df = df_snapshot.copy()

# Format columns for better readability
display_df['Date Loaded'] = display_df['date_loaded'].dt.strftime('%Y-%m-%d')
display_df['Vessel Name'] = display_df['vessel_name']
display_df['Grade'] = display_df['grade']
display_df['Volume (Mbbls)'] = (display_df['volume_bbls'] / 1e6).round(2)
display_df['For Orders Date'] = display_df['for_orders_date'].dt.strftime('%Y-%m-%d')
# Handle still unsold cargoes - based on snapshot date
display_df['Date Sold'] = display_df.apply(
    lambda row: 'Still Unsold' if (pd.isna(row['date_sold']) or row['date_sold'] > snapshot_dt) else row['date_sold'].strftime('%Y-%m-%d'),
    axis=1
)
display_df['Days to Sold'] = display_df['days_to_sold'].round(1)
# Add Sold to Destination column
if 'sold_destination' in display_df.columns:
    display_df['Sold to Destination'] = display_df.apply(
        lambda row: (
            'Still Unsold' if (pd.isna(row['date_sold']) or row['date_sold'] > snapshot_dt)
            else (
                row['sold_destination'] if pd.notna(row['sold_destination'])
                else 'N/A'
            )
        ),
        axis=1
    )
else:
    display_df['Sold to Destination'] = display_df.apply(
        lambda row: 'Still Unsold' if (pd.isna(row['date_sold']) or row['date_sold'] > snapshot_dt) else 'N/A',
        axis=1
    )
# Add status column based on snapshot date
display_df['Status'] = display_df.apply(
    lambda row: '🔴 Still Unsold' if (pd.isna(row['date_sold']) or row['date_sold'] > snapshot_dt) else '✅ Sold',
    axis=1
)

# --- SUMMARY STATS ---
# Using snapshot-filtered data
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Unsold Cargoes", f"{df_snapshot['vessel_name'].nunique():,}")
# Count unique vessels that are still unsold at snapshot date
still_unsold_vessels_snapshot = df_snapshot[
    (df_snapshot["date_sold"].isna() | (df_snapshot["date_sold"] > snapshot_dt)) &
    (df_snapshot["discharge_date"].isna() | (df_snapshot["discharge_date"] > snapshot_dt) if 'discharge_date' in df_snapshot.columns else True)
]['vessel_name'].nunique()
col2.metric("🔴 Still Unsold", still_unsold_vessels_snapshot)
col3.metric("Avg Days to Sold", f"{df_snapshot['days_to_sold'].mean():.1f}")
# Total volume unsold at snapshot date
col4.metric("Total Unsold Volume", f"{df_snapshot['volume_bbls'].sum()/1e6:.2f} Mbbls")

# --- DETAILED TABLE OF ALL UNSOLD CARGOES ---
st.subheader("📋 Detailed Unsold Cargo Information")

# Select and order columns for display
columns_to_show = [
    'Status',
    'Vessel Name',
    'Grade',
    'Date Loaded',
    'Volume (Mbbls)',
    'For Orders Date',
    'Date Sold',
    'Sold to Destination',
    'Days to Sold'
]

# Sort by date_loaded (oldest first)
display_df = display_df.sort_values('date_loaded', ascending=True)

# Add download button
csv = display_df[columns_to_show].to_csv(index=False)
st.download_button(
    label="📥 Download as CSV",
    data=csv,
    file_name=f"unsold_cargoes_snapshot_{snapshot_date}_{date_start}_{date_end}.csv",
    mime="text/csv"
)

# Display the table with formatting
try:
    # Try using column_config for newer Streamlit versions
    st.dataframe(
        display_df[columns_to_show],
        use_container_width=True,
        hide_index=True,
        column_config={
            "Vessel Name": st.column_config.TextColumn("Vessel Name", width="medium"),
            "Grade": st.column_config.TextColumn("Crude Grade", width="small"),
            "Date Loaded": st.column_config.DateColumn("Date Loaded", format="YYYY-MM-DD", width="small"),
            "Volume (Mbbls)": st.column_config.NumberColumn("Volume (Mbbls)", format="%.2f", width="small"),
            "For Orders Date": st.column_config.DateColumn("For Orders Date", format="YYYY-MM-DD", width="small"),
            "Date Sold": st.column_config.TextColumn("Date Sold", width="small"),
            "Sold to Destination": st.column_config.TextColumn("Sold to Destination", width="medium"),
            "Days to Sold": st.column_config.NumberColumn("Days to Sold", format="%.1f", width="small"),
        }
    )
except AttributeError:
    # Fallback for older Streamlit versions
    st.dataframe(
        display_df[columns_to_show],
        use_container_width=True,
        hide_index=True
    )

# --- EVOLUTION CHART (based on date range, not snapshot) ---
st.subheader("📈 Evolution of Unsold Vessels Over Time")

# Calculate unsold vessels count for each date in the range
def calculate_unsold_evolution(df, date_start, date_end):
    """Calculate the number of unsold vessels at each date in the range"""
    # Ensure dates are datetime
    date_start = pd.to_datetime(date_start)
    date_end = pd.to_datetime(date_end)
    
    # Use daily frequency for ranges up to 90 days, weekly for longer ranges
    days_diff = (date_end - date_start).days
    if days_diff > 90:
        freq = 'W'  # Weekly
        st.info(f"💡 Date range is {days_diff} days. Showing weekly aggregation for better performance.")
    else:
        freq = 'D'  # Daily
    
    date_range = pd.date_range(start=date_start, end=date_end, freq=freq)
    evolution_data = []
    
    for date in date_range:
        # Count vessels that were unsold at this date
        # A vessel is unsold at date X if:
        # 1. It was loaded on or before date X
        # 2. It was marked "for orders" on or before date X
        # 3. It was NOT sold yet (or sold after date X)
        # 4. It was NOT discharged yet (or discharged after date X)
        unsold_at_date = df[
            (df['date_loaded'] <= date) &
            (df['for_orders_date'] <= date) &
            (
                (df['date_sold'].isna()) | 
                (df['date_sold'] > date)
            ) &
            (
                (df['discharge_date'].isna()) | 
                (df['discharge_date'] > date) if 'discharge_date' in df.columns else True
            )
        ]
        
        unique_vessels = unsold_at_date['vessel_name'].nunique()
        evolution_data.append({
            'date': date,
            'unsold_vessels': unique_vessels
        })
    
    return pd.DataFrame(evolution_data)

# Calculate evolution data
evolution_df = calculate_unsold_evolution(df, date_start, date_end)

# Create evolution chart
fig_evolution = px.line(
    evolution_df, 
    x='date', 
    y='unsold_vessels',
    title="Number of Unsold Vessels Over Time",
    labels={
        'date': 'Date',
        'unsold_vessels': 'Number of Unsold Vessels'
    }
)
fig_evolution.update_traces(
    line_color='#ff6b6b',
    line_width=3,
    mode='lines+markers',
    marker_size=4,
    hovertemplate='<b>Date:</b> %{x}<br><b>Unsold Vessels:</b> %{y}<extra></extra>'
)
fig_evolution.update_layout(
    height=400,
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    title_font=dict(color='white', size=16, family='Arial Black'),
    xaxis=dict(title_font=dict(color='white', size=12, family='Arial Black'), tickfont=dict(color='white', size=10)),
    yaxis=dict(title_font=dict(color='white', size=12, family='Arial Black'), tickfont=dict(color='white', size=10))
)
st.plotly_chart(fig_evolution, width='stretch')

# --- CHARTS ---
st.subheader("📊 Unsold Cargo Trends (as of Snapshot Date)")

# 1️⃣ Volume over time - improved formatting
# Use snapshot-filtered data
daily = df_snapshot.groupby("snapshot_date")["volume_bbls"].sum().reset_index()
fig1 = px.line(daily, x="snapshot_date", y="volume_bbls", 
               title="Daily Unsold Cargo Volume Over Time",
               labels={"volume_bbls": "Unsold Volume (bbls)", "snapshot_date": "Date"})
fig1.update_traces(
    line_color='steelblue', 
    line_width=3, 
    mode='lines+markers', 
    marker_size=4,
    hovertemplate='<b>Date:</b> %{x}<br><b>Volume:</b> %{y:,.0f} bbls<extra></extra>'
)
fig1.update_layout(
    height=400,
    yaxis=dict(tickformat=".2s"),  # Format as millions
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)'
)
st.plotly_chart(fig1, width='stretch')

# 2️⃣ Monthly unsold by grade - improved with top grades only
# Use snapshot-filtered data
monthly = (df_snapshot.groupby(["month", "grade"])
              .agg(volume_bbls=('volume_bbls', 'sum'),
                   vessel_count=('vessel_name', pd.Series.nunique))
              .reset_index())

# Get top N grades by total volume
top_grades = monthly.groupby("grade")["volume_bbls"].sum().nlargest(8).index.tolist()

# Group smaller grades into "Others"
monthly['grade_grouped'] = monthly['grade'].apply(
    lambda x: x if x in top_grades else 'Others'
)

# Aggregate grouped data
monthly_grouped = monthly.groupby(["month", "grade_grouped"])["volume_bbls"].sum().reset_index()

# Calculate total unique vessels per month from snapshot-filtered DataFrame
total_vessels_per_month = df_snapshot.groupby("month")["vessel_name"].nunique().reset_index(name="total_vessels")

# Calculate total volume per month (sum of all segments)
total_monthly_volume = monthly_grouped.groupby("month")["volume_bbls"].sum().reset_index(name="total_volume")

# Merge for text annotations
monthly_summary_for_text = pd.merge(total_monthly_volume, total_vessels_per_month, on="month")

# Sort grades for consistent legend order
grade_order = top_grades + ['Others']
monthly_grouped['grade_grouped'] = pd.Categorical(
    monthly_grouped['grade_grouped'], 
    categories=grade_order, 
    ordered=True
)
monthly_grouped = monthly_grouped.sort_values(['month', 'grade_grouped'])

# Custom color palette avoiding orange/red clashes - using distinct colors
custom_colors = [
    '#1f77b4',  # Blue
    '#2ca02c',  # Green
    '#9467bd',  # Purple
    '#8c564b',  # Brown
    '#e377c2',  # Pink
    '#7f7f7f',  # Gray
    '#bcbd22',  # Olive
    '#17becf',  # Cyan
    '#aec7e8'   # Light Blue (replacing orange)
]

fig2 = px.bar(monthly_grouped, x="month", y="volume_bbls", color="grade_grouped",
              title="Unsold Crude Volumes by Grade (Top 8 + Others)",
              labels={"volume_bbls": "Volume (bbls)", "month": "Month", "grade_grouped": "Grade"},
              color_discrete_sequence=custom_colors)
fig2.update_layout(
    barmode="stack", 
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    height=500,
    legend=dict(
        orientation="v",
        yanchor="top",
        y=1,
        xanchor="left",
        x=1.02
    ),
    xaxis=dict(tickangle=45)
)
fig2.update_traces(
    hovertemplate='<b>%{fullData.name}</b><br>Month: %{x}<br>Volume: %{y:,.0f} bbls (%{y:,.2e})<extra></extra>'
)

# Add vessel count text at the top of each bar - black and bold with white outline for clarity
# Using annotation approach for better visibility
for idx, row in monthly_summary_for_text.iterrows():
    fig2.add_annotation(
        x=row['month'],
        y=row['total_volume'] * 1.02,
        text=f"<b>{int(row['total_vessels'])}</b>",
        showarrow=False,
        font=dict(
            color='#000000',  # Black
            size=15,
            family='Arial Black',
        ),
        bgcolor='rgba(255, 255, 255, 0.8)',  # White background for visibility
        bordercolor='#000000',
        borderwidth=2,
        borderpad=4,
    )
st.plotly_chart(fig2, width='stretch')

# 3️⃣ Avg days-to-sold - sorted by value
# Use snapshot-filtered data
grade_avg = df_snapshot.groupby("grade")["days_to_sold"].mean().reset_index()
grade_avg = grade_avg.sort_values("days_to_sold", ascending=False)
fig3 = px.bar(grade_avg, x="grade", y="days_to_sold",
              title="Average Days-to-Sold per Grade",
              labels={"days_to_sold": "Average Days", "grade": "Crude Grade"},
              color="days_to_sold", 
              color_continuous_scale="Viridis")
fig3.update_layout(
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    xaxis=dict(tickangle=45),
    height=400,
    yaxis=dict(title="Days")
)
fig3.update_traces(
    hovertemplate='<b>%{x}</b><br>Avg Days: %{y:.1f}<extra></extra>'
)
st.plotly_chart(fig3, width='stretch')
