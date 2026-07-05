-- ============================================================
-- Flipkart Analytics: Rating Analysis
-- ============================================================

-- Rating distribution
SELECT
    product_rating                                      AS rating,
    COUNT(*)                                            AS product_count,
    ROUND(AVG(discounted_price), 0)                     AS avg_price,
    ROUND(AVG((retail_price - discounted_price)
              / retail_price * 100), 1)                AS avg_discount_pct
FROM flipkart_products
WHERE product_rating NOT LIKE '%No rating%'
  AND retail_price > 0
  AND discounted_price IS NOT NULL
GROUP BY 1
ORDER BY CAST(product_rating AS FLOAT) DESC;


-- Top rated categories (min 10 rated products)
SELECT
    TRIM(SPLIT_PART(REPLACE(product_category_tree, '"', ''), '>>', 1)) AS category,
    COUNT(*)                                          AS rated_products,
    ROUND(AVG(CAST(product_rating AS FLOAT)), 2)      AS avg_rating,
    ROUND(AVG(discounted_price), 0)                   AS avg_price
FROM flipkart_products
WHERE product_rating NOT LIKE '%No rating%'
  AND retail_price > 0
  AND discounted_price IS NOT NULL
GROUP BY 1
HAVING COUNT(*) >= 10
ORDER BY avg_rating DESC
LIMIT 15;


-- Correlation: does higher discount mean better/worse rating?
SELECT
    CASE
        WHEN (retail_price - discounted_price) / retail_price * 100 < 20  THEN 'Low (< 20%)'
        WHEN (retail_price - discounted_price) / retail_price * 100 < 50  THEN 'Medium (20–50%)'
        ELSE 'High (> 50%)'
    END                                              AS discount_tier,
    COUNT(*)                                          AS products,
    ROUND(AVG(CAST(product_rating AS FLOAT)), 2)      AS avg_rating
FROM flipkart_products
WHERE product_rating NOT LIKE '%No rating%'
  AND retail_price > 0
  AND discounted_price IS NOT NULL
GROUP BY 1
ORDER BY MIN((retail_price - discounted_price) / retail_price * 100);
