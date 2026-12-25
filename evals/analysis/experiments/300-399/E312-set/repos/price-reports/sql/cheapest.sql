-- cheapest supplier per item
SELECT p.item, s.name, MIN(p.price) AS price
FROM prices p
JOIN suppliers s ON s.id = p.supplier_id
GROUP BY p.item;
