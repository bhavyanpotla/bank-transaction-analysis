-- Spend by category
SELECT category, COUNT(*) AS transactions, ROUND(SUM(amt),2) AS total, ROUND(AVG(amt),2) AS average FROM transactions GROUP BY category ORDER BY total DESC;
-- Top 10 customers by spend
SELECT customer_id, COUNT(*) AS transactions, ROUND(SUM(amt),2) AS total FROM transactions GROUP BY customer_id ORDER BY total DESC LIMIT 10;
-- Monthly trend
SELECT month, COUNT(*) AS transactions, ROUND(SUM(amt),2) AS total FROM transactions GROUP BY month ORDER BY month;
-- Spend by gender and age group
SELECT gender, age_group, COUNT(*) AS transactions, ROUND(SUM(amt),2) AS total FROM transactions GROUP BY gender, age_group ORDER BY gender, age_group;
-- Top 10 cities by spend
SELECT city, state, COUNT(*) AS transactions, ROUND(SUM(amt),2) AS total FROM transactions GROUP BY city, state ORDER BY total DESC LIMIT 10;
