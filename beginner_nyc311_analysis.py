# BEGINNER NYC 311 PROJECT - 15 ANALYST TASKS
# Install once in Command Prompt:
# pip install pandas matplotlib

import pandas as pd
import matplotlib.pyplot as plt

# 1. Read the same CSV file
data = pd.read_csv("nyc311_raw_sample.csv")

# 2. Prepare date columns
data["created_date"] = pd.to_datetime(data["created_date"], errors="coerce")
data["closed_date"] = pd.to_datetime(data["closed_date"], errors="coerce")

# 3. Calculate resolution time in hours
data["resolution_hours"] = (
    data["closed_date"] - data["created_date"]
).dt.total_seconds() / 3600

# Keep only records with a real, non-negative resolution time
valid = data[
    data["resolution_hours"].notna() &
    (data["resolution_hours"] >= 0)
].copy()

# Make a folder for results
import os
os.makedirs("nyc311_results", exist_ok=True)

# TASK 1: Total distinct requests
print("\nTASK 1 - TOTAL REQUESTS")
print(data["unique_key"].nunique())

# TASK 2: Top 10 complaint categories
print("\nTASK 2 - TOP 10 COMPLAINTS")
top_complaints = data["complaint_type"].value_counts().head(10)
print(top_complaints)
top_complaints.plot(kind="bar", title="Top 10 Complaint Categories")
plt.ylabel("Number of requests")
plt.tight_layout()
plt.savefig("nyc311_results/task_02_top_complaints.png")
plt.show()

# TASK 3: Agency workload
print("\nTASK 3 - AGENCY WORKLOAD")
agency_workload = data["agency"].value_counts()
print(agency_workload)
agency_workload.to_csv("nyc311_results/task_03_agency_workload.csv")
agency_workload.plot(kind="bar", title="Agency Workload")
plt.ylabel("Number of requests")
plt.tight_layout()
plt.savefig("nyc311_results/task_03_agency_workload.png")
plt.show()

# TASK 4: Requests by borough
print("\nTASK 4 - BOROUGH REQUESTS")
borough_count = data["borough"].value_counts()
print(borough_count)
borough_count.plot(kind="bar", title="Requests by Borough")
plt.ylabel("Number of requests")
plt.tight_layout()
plt.savefig("nyc311_results/task_04_borough.png")
plt.show()

# TASK 5: Monthly trend
print("\nTASK 5 - MONTHLY TREND")
data["month"] = data["created_date"].dt.to_period("M").astype(str)
monthly_count = data.groupby("month")["unique_key"].count()
print(monthly_count)
monthly_count.to_csv("nyc311_results/task_05_monthly_trend.csv")
monthly_count.plot(kind="line", marker="o", title="Monthly Request Trend")
plt.ylabel("Number of requests")
plt.tight_layout()
plt.savefig("nyc311_results/task_05_monthly_trend.png")
plt.show()

# TASK 6: Demand by weekday and hour
print("\nTASK 6 - WEEKDAY AND HOUR")
data["weekday"] = data["created_date"].dt.day_name()
data["hour"] = data["created_date"].dt.hour
weekday_hour = data.groupby(["weekday", "hour"]).size().reset_index(name="requests")
print(weekday_hour.sort_values("requests", ascending=False).head(10))
weekday_hour.to_csv("nyc311_results/task_06_weekday_hour.csv", index=False)

# TASK 7: Status distribution
print("\nTASK 7 - STATUS DISTRIBUTION")
status_count = data["status"].value_counts()
print(status_count)
status_count.plot(kind="pie", autopct="%1.1f%%", title="Request Status")
plt.ylabel("")
plt.tight_layout()
plt.savefig("nyc311_results/task_07_status.png")
plt.show()

# TASK 8: Descriptive statistics for resolution time
print("\nTASK 8 - RESOLUTION TIME STATISTICS")
print(valid["resolution_hours"].describe())

# TASK 9: Median resolution time by complaint category
print("\nTASK 9 - MEDIAN BY COMPLAINT")
category_median = valid.groupby("complaint_type")["resolution_hours"].median()
category_median = category_median.sort_values(ascending=False)
print(category_median.head(15))
category_median.to_csv("nyc311_results/task_09_category_median.csv")

# TASK 10: Median resolution time by agency
print("\nTASK 10 - MEDIAN BY AGENCY")
agency_median = valid.groupby("agency")["resolution_hours"].median()
agency_median = agency_median.sort_values(ascending=False)
print(agency_median)
agency_median.to_csv("nyc311_results/task_10_agency_median.csv")

# TASK 11: IQR outlier check
print("\nTASK 11 - IQR OUTLIERS")
q1 = valid["resolution_hours"].quantile(0.25)
q3 = valid["resolution_hours"].quantile(0.75)
iqr = q3 - q1
upper_limit = q3 + (1.5 * iqr)
outliers = valid[valid["resolution_hours"] > upper_limit]
print("Q1:", q1)
print("Q3:", q3)
print("IQR:", iqr)
print("Upper limit:", upper_limit)
print("Number of high outliers:", len(outliers))
outliers.to_csv("nyc311_results/task_11_outliers.csv", index=False)

# TASK 12: Skewness and distribution
print("\nTASK 12 - SKEWNESS")
print("Skewness:", valid["resolution_hours"].skew())
valid["resolution_hours"].plot(kind="hist", bins=30, title="Resolution Time Distribution")
plt.xlabel("Resolution time in hours")
plt.tight_layout()
plt.savefig("nyc311_results/task_12_resolution_histogram.png")
plt.show()

# TASK 13: Geographic complaint concentration by borough
print("\nTASK 13 - GEOGRAPHIC SUMMARY")
geo_count = data.groupby("borough")["has_coordinates"].sum()
print(geo_count)
geo_count.to_csv("nyc311_results/task_13_geographic_summary.csv")

# TASK 14: Recorded closure rate by agency
print("\nTASK 14 - CLOSURE RATE")
closure = data.groupby("agency").agg(
    total_requests=("unique_key", "count"),
    closed_requests=("is_closed", "sum")
)
closure["closure_rate_percent"] = (
    closure["closed_requests"] / closure["total_requests"] * 100
)
print(closure.sort_values("closure_rate_percent", ascending=False))
closure.to_csv("nyc311_results/task_14_closure_rate.csv")

# TASK 15: High-volume categories with long median resolution time
print("\nTASK 15 - HIGH VOLUME AND LONG RESOLUTION")
category_data = valid.groupby("complaint_type").agg(
    total_requests=("unique_key", "count"),
    median_hours=("resolution_hours", "median")
)

# Use the 75th percentile as the high-volume and long-time cutoff
volume_limit = category_data["total_requests"].quantile(0.75)
time_limit = category_data["median_hours"].quantile(0.75)

important_categories = category_data[
    (category_data["total_requests"] >= volume_limit) &
    (category_data["median_hours"] >= time_limit)
]

print(important_categories.sort_values("total_requests", ascending=False))
important_categories.to_csv("nyc311_results/task_15_priority_categories.csv")

print("\nAll 15 tasks completed.")
print("Charts and result files are saved in the nyc311_results folder.")
