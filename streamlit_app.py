
import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# Page settings
st.set_page_config(
    page_title="NYC 311 Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("NYC 311 Service Request Dashboard")
st.write("Analyze complaints, agencies and resolution times.")

# Connect to MySQL
try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="janajoseph",
        database="urban_pulse_db"
    )

    query = "SELECT * FROM service_requests"
    data = pd.read_sql(query, connection)

    connection.close()

except Exception as error:
    st.error("Database connection failed.")
    st.write(error)
    st.stop()

# Check data
if data.empty:
    st.warning("No records found in the database.")
    st.stop()

# Convert dates
data["created_date"] = pd.to_datetime(
    data["created_date"], errors="coerce"
)

data["closed_date"] = pd.to_datetime(
    data["closed_date"], errors="coerce"
)

# Calculate resolution hours
data["resolution_hours"] = (
    data["closed_date"] - data["created_date"]
).dt.total_seconds() / 3600

# Sidebar filters
st.sidebar.header("Dashboard Filters")

# Date filter
min_date = data["created_date"].min().date()
max_date = data["created_date"].max().date()

start_date = st.sidebar.date_input(
    "Start Date", min_date
)

end_date = st.sidebar.date_input(
    "End Date", max_date
)

# Borough filter
borough_list = sorted(
    data["borough"].dropna().unique()
)

selected_borough = st.sidebar.multiselect(
    "Select Borough",
    borough_list,
    default=borough_list
)

# Complaint filter
complaint_list = sorted(
    data["complaint_type"].dropna().unique()
)

selected_complaint = st.sidebar.multiselect(
    "Select Complaint Type",
    complaint_list
)

# Apply filters
filtered_data = data.copy()

filtered_data = filtered_data[
    (filtered_data["created_date"].dt.date >= start_date) &
    (filtered_data["created_date"].dt.date <= end_date)
]

filtered_data = filtered_data[
    filtered_data["borough"].isin(selected_borough)
]

if selected_complaint:
    filtered_data = filtered_data[
        filtered_data["complaint_type"].isin(selected_complaint)
    ]

# Check filtered data
if filtered_data.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# Calculate KPIs
total_requests = filtered_data["unique_key"].nunique()

closed_requests = filtered_data[
    filtered_data["is_closed"] == 1
]

open_requests = filtered_data[
    filtered_data["is_closed"] != 1
]

closure_rate = (
    len(closed_requests) / len(filtered_data)
) * 100

valid_resolution = filtered_data[
    (filtered_data["resolution_hours"].notna()) &
    (filtered_data["resolution_hours"] >= 0)
]

if len(valid_resolution) > 0:

    median_resolution = valid_resolution[
        "resolution_hours"
    ].median()

    over_72 = (
        len(valid_resolution[
            valid_resolution["resolution_hours"] > 72
        ]) / len(valid_resolution)
    ) * 100

else:
    median_resolution = 0
    over_72 = 0

# Display five KPIs
st.subheader("Dashboard KPIs")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Requests",
    total_requests
)

col2.metric(
    "Recorded Closure",
    str(round(closure_rate, 2)) + "%"
)

col3.metric(
    "Open Requests",
    len(open_requests)
)

col4.metric(
    "Median Resolution",
    str(round(median_resolution, 2)) + " hrs"
)

col5.metric(
    "Over 72 Hours",
    str(round(over_72, 2)) + "%"
)

st.divider()

# Navigation
page = st.sidebar.radio(
    "Select Dashboard Page",
    [
        "Overview",
        "Complaint Analysis",
        "Agency Analysis",
        "Resolution Analysis",
        "Geographic Analysis",
        "Data Preview"
    ]
)

# PAGE 1 - OVERVIEW
if page == "Overview":

    st.header("Request Overview")

    borough_count = filtered_data[
        "borough"
    ].value_counts().reset_index()

    borough_count.columns = [
        "Borough", "Requests"
    ]

    fig = px.bar(
        borough_count,
        x="Borough",
        y="Requests",
        title="Requests by Borough"
    )

    st.plotly_chart(fig, use_container_width=True)

    monthly = filtered_data.copy()

    monthly["Month"] = monthly[
        "created_date"
    ].dt.strftime("%Y-%m")

    monthly_count = monthly.groupby(
        "Month"
    ).size().reset_index(name="Requests")

    fig = px.line(
        monthly_count,
        x="Month",
        y="Requests",
        markers=True,
        title="Monthly Request Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

# PAGE 2 - COMPLAINT ANALYSIS
elif page == "Complaint Analysis":

    st.header("Complaint Analysis")

    complaint_count = filtered_data[
        "complaint_type"
    ].value_counts().head(10).reset_index()

    complaint_count.columns = [
        "Complaint", "Requests"
    ]

    fig = px.bar(
        complaint_count,
        x="Requests",
        y="Complaint",
        orientation="h",
        title="Top 10 Complaint Categories"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(complaint_count)

# PAGE 3 - AGENCY ANALYSIS
elif page == "Agency Analysis":

    st.header("Agency Workload")

    agency_count = filtered_data[
        "agency"
    ].value_counts().reset_index()

    agency_count.columns = [
        "Agency", "Requests"
    ]

    fig = px.bar(
        agency_count,
        x="Agency",
        y="Requests",
        title="Requests by Agency"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(agency_count)

# PAGE 4 - RESOLUTION ANALYSIS
elif page == "Resolution Analysis":

    st.header("Resolution Time Analysis")

    if len(valid_resolution) > 0:

        fig = px.histogram(
            valid_resolution,
            x="resolution_hours",
            nbins=30,
            title="Resolution Time Distribution"
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

        st.write(
            "Median Resolution:",
            round(median_resolution, 2),
            "hours"
        )

        st.write(
            "Valid Resolution Records:",
            len(valid_resolution)
        )

    else:
        st.info("No valid resolution records available.")

# PAGE 5 - GEOGRAPHIC ANALYSIS
elif page == "Geographic Analysis":

    st.header("Geographic Complaint Analysis")

    geo_data = filtered_data.dropna(
        subset=["latitude", "longitude"]
    )

    if len(geo_data) > 0:

        st.map(
            geo_data[
                ["latitude", "longitude"]
            ].rename(
                columns={
                    "latitude": "lat",
                    "longitude": "lon"
                }
            )
        )

        st.write(
            "Records with coordinates:",
            len(geo_data)
        )

    else:
        st.info("No usable coordinates available.")

# PAGE 6 - DATA PREVIEW
elif page == "Data Preview":

    st.header("Filtered Request Records")

    st.write(
        "Number of filtered records:",
        len(filtered_data)
    )

    st.dataframe(
        filtered_data,
        use_container_width=True
    )

    csv = filtered_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Filtered Data",
        csv,
        "filtered_nyc311.csv",
        "text/csv"
    )

st.divider()

st.caption(
    "NYC 311 Analytics | Recorded closure is not citizen satisfaction. "
    "72 hours is an illustrative project threshold."
)
