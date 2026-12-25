SELECT date_trunc('month', created_at) AS month, sum(amount_cents) AS cents
FROM invoices
GROUP BY 1
ORDER BY 1;
