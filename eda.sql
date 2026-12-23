SELECT segment, COUNT(*) AS n, SUM(visit) AS visits,
       SUM(conversion) AS purchases, SUM(cents) AS revenue_cents,
       SUM(cents*cents) AS revenue_sq_cents,
       AVG(recency) AS avg_recency, AVG(history) AS avg_history,
       AVG(newbie) AS newbie_share
FROM dev GROUP BY segment ORDER BY segment;
