-- ============================================================
-- Flipkart Analytics: Category Performance
-- ============================================================

-- Top categories by product count and avg pricing
SELECT
    TRIM(SPLIT_PART(REPLACE(product_category_tree, '"', ''), '>>', 1)) AS category,
    COUNT(*)                                                             AS product_count,
    ROUND(AVG(retail_price), 2)                                         AS avg_retail_price,
    ROUND(AVG(discounted_price), 2)                                      AS avg_discounted_price,
    ROUND(AVG((retail_price - discounted_price) / retail_price * 100), 1) AS avg_discount_pct,
    ROUND(AVG(retail_price - discounted_price), 2)                       AS avg_savings_inr
FROM flipkart_products
WHERE retail_price IS NOT NULL
  AND discounted_price IS NOT NULL
GROUP BY 1
HAVING COUNT(*) >= 50
ORDER BY product_count DESC
LIMIT 20;


-- Categories with highest average discount
SELECT
    TRIM(SPLIT_PART(REPLACE(product_category_tree, '"', ''), '>>', 1)) AS category,
    COUNT(*)                                                             AS product_count,
    ROUND(AVG((retail_price - discounted_price) / retail_price * 100), 1) AS avg_discount_pct,
    ROUND(MAX((retail_price - discounted_price) / retail_price * 100), 1) AS max_discount_pct,
    ROUND(MIN((retail_price - discounted_price) / retail_price * 100), 1) AS min_discount_pct
FROM flipkart_products
WHERE retail_price > 0 AND discounted_price IS NOT NULL
GROUP BY 1
HAVING COUNT(*) >= 50
ORDER BY avg_discount_pct DESC
LIMIT 15;
