-- price changes per item and supplier
SELECT item, supplier_id, valid_from, price,
       price - LAG(price) OVER (
         PARTITION BY item, supplier_id ORDER BY valid_from
       ) AS change
FROM prices
ORDER BY item, supplier_id, valid_from;
