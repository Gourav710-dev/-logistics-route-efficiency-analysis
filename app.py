import streamlit as st
import pandas as pd
import plotly.express as px

# Dashboard title
st.title("Logistics Route Efficiency Dashboard")

# Load dataset
df = pd.read_excel("Nassau Candy Distributor unified.xlsx")

# Product-Factory Mapping
product_factory = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory"
}

# Create Factory column
df['Factory'] = df['Product Name'].map(product_factory)

# Convert dates
df['Order Date'] = pd.to_datetime(df['Order Date'])
df['Ship Date'] = pd.to_datetime(df['Ship Date'])

# =========================
# SIDEBAR FILTERS
# =========================

st.sidebar.header("Dashboard Filters")

# Date Range Filter
start_date = st.sidebar.date_input(
    "Start Date",
    df['Order Date'].min()
)

end_date = st.sidebar.date_input(
    "End Date",
    df['Order Date'].max()
)

# Region Filter
selected_region = st.sidebar.multiselect(
    "Select Region",
    options=df['Region'].unique(),
    default=df['Region'].unique()
)

# State Filter
selected_state = st.sidebar.multiselect(
    "Select State",
    options=df['State/Province'].unique(),
    default=df['State/Province'].unique()
)

# Ship Mode Filter
selected_ship_mode = st.sidebar.multiselect(
    "Select Ship Mode",
    options=df['Ship Mode'].unique(),
    default=df['Ship Mode'].unique()
)

# Lead Time Threshold Slider
lead_time_threshold = st.sidebar.slider(
    "Lead Time Threshold",
    min_value=0,
    max_value=20,
    value=5
)

# =========================
# APPLY FILTERS
# =========================

filtered_df = df[
    (df['Order Date'] >= pd.to_datetime(start_date)) &
    (df['Order Date'] <= pd.to_datetime(end_date)) &
    (df['Region'].isin(selected_region)) &
    (df['State/Province'].isin(selected_state)) &
    (df['Ship Mode'].isin(selected_ship_mode))
]

# Calculate Shipping Lead Time
filtered_df['Shipping Lead Time'] = (
    filtered_df['Ship Date'] - filtered_df['Order Date']
).dt.days

# Delayed Shipment Flag
filtered_df['Delayed'] = (
    filtered_df['Shipping Lead Time']
    > lead_time_threshold
)
# Create Route
filtered_df['Route'] = (
    filtered_df['Factory'] + " → " + filtered_df['State/Province']
)

# Route Summary
route_summary = filtered_df.groupby('Route').agg(
    Total_Shipments=('Order ID', 'count'),
    Average_Lead_Time=('Shipping Lead Time', 'mean')
).reset_index()

# Sort routes
route_summary = route_summary.sort_values(
    by='Average_Lead_Time'
)

# Show Overview
st.subheader("Route Efficiency Overview")
st.dataframe(route_summary)

# Top 10 Routes
st.subheader("Top 10 Fastest Routes")
st.dataframe(route_summary.head(10))

# Bottom 10 Routes
st.subheader("Bottom 10 Slowest Routes")
st.dataframe(route_summary.tail(10))

# Chart
st.subheader("Average Lead Time by Route")

st.bar_chart(
    route_summary.set_index('Route')['Average_Lead_Time']
)

# State-level shipping analysis
state_summary = filtered_df.groupby('State/Province').agg(
    Average_Lead_Time=('Shipping Lead Time', 'mean'),
    Total_Shipments=('Order ID', 'count')
).reset_index()

st.subheader("US Shipping Efficiency Heatmap")

fig = px.choropleth(
    state_summary,
    locations='State/Province',
    locationmode="USA-states",
    color='Average_Lead_Time',
    scope="usa",
    hover_name='State/Province',
    color_continuous_scale='Reds',
    title='Average Shipping Lead Time by State'
)

st.plotly_chart(fig)

# Regional bottleneck analysis
region_summary = filtered_df.groupby('Country/Region').agg(
    Average_Lead_Time=('Shipping Lead Time', 'mean'),
    Total_Shipments=('Order ID', 'count')
).reset_index()

st.subheader("Regional Bottleneck Visualization")

fig2 = px.bar(
    region_summary,
    x='Country/Region',
    y='Average_Lead_Time',
    color='Total_Shipments',
    title='Regional Shipping Bottlenecks'
)

st.plotly_chart(fig2)

# Ship Mode Performance Analysis

st.subheader("Ship Mode Lead Time Comparison")

# Group by Ship Mode
ship_mode_summary = filtered_df.groupby('Ship Mode').agg(
    Average_Lead_Time=('Shipping Lead Time', 'mean'),
    Total_Shipments=('Order ID', 'count')
).reset_index()

# Display Table
st.dataframe(ship_mode_summary)

# Bar Chart
fig3 = px.bar(
    ship_mode_summary,
    x='Ship Mode',
    y='Average_Lead_Time',
    color='Ship Mode',
    title='Average Lead Time by Shipping Method'
)

st.plotly_chart(fig3)

# Route Drill-Down Section

st.subheader("Route Drill-Down Analysis")

# State Selection
selected_state = st.selectbox(
    "Select State/Province",
    filtered_df['State/Province'].unique()
)

# Filter data for selected state
state_data = filtered_df[
   filtered_df['State/Province'] == selected_state
]

st.subheader(f"Performance Insights for {selected_state}")

# KPI Summary
state_summary = state_data.groupby('Route').agg(
    Total_Shipments=('Order ID', 'count'),
    Average_Lead_Time=('Shipping Lead Time', 'mean')
).reset_index()

# Display Table
st.dataframe(state_summary)

fig4 = px.bar(
    state_summary,
    x='Route',
    y='Average_Lead_Time',
    color='Total_Shipments',
    title=f'Route Performance in {selected_state}'
)

st.plotly_chart(fig4)

st.subheader("Order-Level Shipment Timeline")

timeline_data = state_data[[
    'Order ID',
    'Order Date',
    'Ship Date',
    'Shipping Lead Time',
    'Ship Mode'
]]

st.dataframe(timeline_data)

