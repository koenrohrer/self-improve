-- average price per item and supplier country
SELECT s.country, p.item, AVG(p.price) AS avg_price
FROM prices p, suppliers s
WHERE s.id = p.supplier_id
GROUP BY s.country, p.item;
