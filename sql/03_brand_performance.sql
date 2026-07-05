-- ============================================================
-- Flipkart Analytics: Brand Performance
-- ============================================================

-- Top brands by product count with pricing & discount
SELECT
    brand,
    COUNT(*)                                                                  AS product_count,
    ROUND(AVG(retail_price), 0)                                               AS avg_retail_price,
    ROUND(AVG(discounted_price), 0)                                            AS avg_final_price,
    ROUND(AVG((retail_price - discounted_price) / retail_price * 100), 1)     AS avg_discount_pct,
    SUM(CASE WHEN is_FK_Advantage_product = 'TRUE' THEN 1 ELSE 0 END)         AS fk_advantage_products,
    ROUND(SUM(CASE WHEN is_FK_Advantage_product = 'TRUE' THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 1)                                               AS fk_advantage_pct
FROM flipkart_products
WHERE brand IS NOT NULL
  AND retail_price > 0
  AND discounted_price IS NOT NULL
GROUP BY brand
HAVING COUNT(*) >= 20
ORDER BY product_count DESC
LIMIT 25;


-- FK Advantage vs Regular: performance comparison
SELECT
    is_FK_Advantage_product                                                   AS fk_advantage,
    COUNT(*)                                                                   AS product_count,
    ROUND(AVG(retail_price), 0)                                                AS avg_retail_price,
    ROUND(AVG(discounted_price), 0)                                             AS avg_final_price,
    ROUND(AVG((retail_price - discounted_price) / retail_price * 100), 1)      AS avg_discount_pct,
    ROUND(AVG(CASE WHEN product_rating NOT LIKE '%No rating%'
                   THEN CAST(product_rating AS FLOAT) END), 2)                 AS avg_rating
FROM flipkart_products
WHERE retail_price > 0 AND discounted_price IS NOT NULL
GROUP BY 1;
