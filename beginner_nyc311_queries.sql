-- NYC 311 PROJECT - BEGINNER MYSQL QUERIES
-- Run this file in MySQL Workbench after loading the CSV into service_requests.

CREATE DATABASE IF NOT EXISTS urban_pulse_db;
USE urban_pulse_db;

CREATE TABLE IF NOT EXISTS service_requests (
    unique_key BIGINT PRIMARY KEY,
    created_date DATETIME,
    agency VARCHAR(50),
    complaint_type VARCHAR(150),
    descriptor VARCHAR(255),
    borough VARCHAR(50),
    status VARCHAR(50),
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    closed_date DATETIME,
    is_closed TINYINT,
    has_coordinates TINYINT
);

-- 1. Total distinct request volume
SELECT COUNT(DISTINCT unique_key) AS total_requests
FROM service_requests;

-- 2. Top 10 complaint categories
SELECT complaint_type, COUNT(*) AS total_complaints
FROM service_requests
GROUP BY complaint_type
ORDER BY total_complaints DESC
LIMIT 10;

-- 3. Agency workload distribution
SELECT agency, COUNT(*) AS total_requests
FROM service_requests
GROUP BY agency
ORDER BY total_requests DESC;

-- 4. Request volume by borough
SELECT borough, COUNT(*) AS total_requests
FROM service_requests
GROUP BY borough
ORDER BY total_requests DESC;

-- 5. Monthly request trend
SELECT YEAR(created_date) AS request_year,
       MONTH(created_date) AS request_month,
       COUNT(*) AS total_requests
FROM service_requests
GROUP BY YEAR(created_date), MONTH(created_date)
ORDER BY request_year, request_month;

-- 6. Demand by weekday and hour
SELECT DAYNAME(created_date) AS weekday_name,
       HOUR(created_date) AS request_hour,
       COUNT(*) AS total_requests
FROM service_requests
GROUP BY DAYNAME(created_date), HOUR(created_date)
ORDER BY total_requests DESC;

-- 7. Recorded request status distribution
SELECT status, COUNT(*) AS total_requests
FROM service_requests
GROUP BY status
ORDER BY total_requests DESC;

-- 8 and 9. Resolution duration summary and category median:
-- Use the beginner Python analysis file for mean, median, quartiles and outliers.
-- MySQL can calculate the basic valid sample and average:
SELECT COUNT(*) AS valid_records,
       ROUND(AVG(TIMESTAMPDIFF(HOUR, created_date, closed_date)), 2) AS average_hours
FROM service_requests
WHERE closed_date IS NOT NULL
  AND closed_date >= created_date;

-- 10. Median resolution duration by agency:
-- Use the beginner Python analysis file for the median calculation.

-- 11. IQR outlier investigation:
-- Use the beginner Python analysis file. It calculates Q1, Q3 and the upper fence.

-- 12. Resolution-time skewness:
-- Use the beginner Python analysis file for skewness and histogram.

-- 13. Geographic complaint concentration
SELECT borough,
       COUNT(*) AS total_requests,
       SUM(has_coordinates) AS requests_with_coordinates
FROM service_requests
GROUP BY borough
ORDER BY total_requests DESC;

-- 14. Recorded closure-rate comparison
SELECT agency,
       COUNT(*) AS total_requests,
       SUM(is_closed) AS closed_requests,
       ROUND(SUM(is_closed) * 100.0 / COUNT(*), 2) AS closure_rate_percent
FROM service_requests
GROUP BY agency
ORDER BY closure_rate_percent DESC;

-- 15. High-volume categories with long median resolution times:
-- Use the beginner Python analysis file. It compares category volume and median time.
