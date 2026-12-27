NYC 311 BEGINNER PROJECT

Files:
1. beginner_nyc311_load.py
   Loads the CSV into MySQL in batches. Change YOUR_MYSQL_PASSWORD first.

2. beginner_nyc311_queries.sql
   Contains beginner SQL queries for the investigations that are straightforward in SQL.
   For median, IQR and skewness, use the Python analysis script to keep the code beginner-friendly.

3. beginner_nyc311_analysis.py
   Runs all 15 investigations with pandas and creates charts and CSV result files.

START:
1. Keep the three files and nyc311_raw_sample (1).csv in the same folder.
2. Install packages:
   pip install pandas matplotlib mysql-connector-python
3. Start MySQL Server.
4. Edit the password in beginner_nyc311_load.py.
5. Run:
   python beginner_nyc311_load.py
6. Open beginner_nyc311_queries.sql in MySQL Workbench and run the queries.
7. Run:
   python beginner_nyc311_analysis.py

IMPORTANT:
The dataset is a short sample (December 18-22, 2026). Do not describe it as a full-year trend.
Only rows with a non-missing closed_date and a non-negative resolution time are used for resolution-time calculations.
The is_closed column is treated as the recorded closure flag. It may not always match the status text.
