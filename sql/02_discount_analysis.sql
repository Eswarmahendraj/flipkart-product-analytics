-- ============================================================
-- Flipkart Analytics: Discount Analysis
-- ============================================================

-- Discount bucket distribution
SELECT
    CASE
        WHEN discount_pct BETWEEN 0  AND 9  THEN '0–10%'
        WHEN discount_pct BETWEEN 10 AND 24 THEN '10–25%'
        WHEN discount_pct BETWEEN 25 AND 49 THEN '25–50%'
        WHEN discount_pct BETWEEN 50 AND 74 THEN '50–75%'
        ELSE '75–100%'
    END                    AS discount_range,
    COUNT(*)               AS product_count,
    ROUND(AVG(retail_price), 0)      AS avg_retail_price,
    ROUND(AVG(discounted_price), 0)  AS avg_final_price
FROM (
    SELECT *,
           ROUND((retail_price - discounted_price) / retail_price * 100, 1) AS discount_pct
    FROM flipkart_products
    WHERE retail_price > 0 AND discounted_price IS NOT NULL
) t
GROUP BY 1
ORDER BY MIN(discount_pct);


-- Products with extreme discounts (>70%)
SELECT
    product_name,
    brand,
    retail_price,
    discounted_price,
    ROUND((retail_price - discounted_price) / retail_price * 100, 1) AS discount_pct,
    (retail_price - discounted_price)                                 AS savings_inr
FROM flipkart_products
WHERE retail_price > 0
  AND discounted_price IS NOT NULL
  AND (retail_price - discounted_price) / retail_price * 100 > 70
ORDER BY discount_pct DESC
LIMIT 20;


-- Median discount by price tier
SELECT
    CASE
        WHEN discounted_price < 500   THEN 'Budget (< ₹500)'
        WHEN discounted_price < 2000  THEN 'Mid-range (₹500–2K)'
        WHEN discounted_price < 10000 THEN 'Premium (₹2K–10K)'
        ELSE 'Luxury (> ₹10K)'
    END AS price_tier,
    COUNT(*) AS products,
    ROUND(AVG((retail_price - discounted_price) / retail_price * 100), 1) AS avg_discount_pct,
    ROUND(AVG(retail_price - discounted_price), 0) AS avg_savings_inr
FROM flipkart_products
WHERE retail_price > 0 AND discounted_price IS NOT NULL
GROUP BY 1
ORDER BY MIN(discounted_price);
