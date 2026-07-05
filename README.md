# 🛒 Flipkart E-Commerce Product Analytics

A complete end-to-end product analytics project built on real Flipkart data — covering pricing intelligence, discount strategy, brand performance, price segmentation, and rating insights.

---

## 📊 Project Overview

| Metric | Value |
|--------|-------|
| **Dataset** | Flipkart E-Commerce Sample (Kaggle) |
| **Products Analysed** | 20,002 |
| **Categories** | 266 |
| **Brands** | 3,499 |
| **Avg Discount** | 40.5% |
| **Avg Rating** | 3.81 / 5 |

---

## 🎯 Business Questions Answered

1. **Which categories have the most products and highest discounts?**
2. **How are discounts distributed — and which price tiers get the best deals?**
3. **Which brands offer the most products, best prices, and steepest discounts?**
4. **How is Flipkart's product catalogue split across budget / mid-range / premium / luxury?**
5. **Do higher discounts lead to better or worse customer ratings?**

---

## 📁 Repository Structure

```
flipkart-product-analytics/
│
├── data/
│   └── flipkart_ecommerce_sample.csv   # Raw dataset (Kaggle)
│
├── sql/
│   ├── 01_category_analysis.sql        # Category performance queries
│   ├── 02_discount_analysis.sql        # Discount distribution & extreme deals
│   ├── 03_brand_performance.sql        # Brand rankings & FK Advantage analysis
│   └── 04_rating_analysis.sql          # Rating distribution & correlations
│
├── visualizations/
│   ├── 01_category_performance.png     # Category product count & discount %
│   ├── 02_discount_analysis.png        # Discount distribution & scatter
│   ├── 03_brand_performance.png        # Brand rankings dashboard
│   ├── 04_price_segmentation.png       # Budget/mid/premium/luxury breakdown
│   └── 05_rating_insights.png          # Rating analysis & correlations
│
├── flipkart_analysis.py                # Main analysis script (all 5 analyses)
├── requirements.txt
└── README.md
```

---

## 🔍 Key Insights

### 💰 Pricing & Discounts
- Average discount across all products is **40.5%** — Flipkart is heavily discount-driven
- Over **30% of products** carry discounts above 50%
- The highest discount observed is **96.5%**
- **Clothing & accessories** dominate in volume; **Electronics** lead in average price

### 🏷️ Price Segmentation
- **Budget products (< ₹500)** make up the largest share — Flipkart caters heavily to value shoppers
- **Luxury products (> ₹10K)** receive fewer but proportionally larger absolute discounts
- FK Advantage products are concentrated in the mid-range and premium tiers

### ⭐ Ratings
- Only **9.2%** of products have ratings — significant data quality insight for business
- Avg rating among rated products: **3.81 / 5**
- Higher discounts show a **slight negative correlation** with ratings — heavily discounted products may be lower quality

### 🏪 FK Advantage
- Only **3.9%** of products carry the FK Advantage badge
- FK Advantage products tend to have slightly higher average ratings

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| **Python** | Data cleaning, analysis, visualisation |
| **Pandas** | Data manipulation |
| **Matplotlib / Seaborn** | Charts and dashboards |
| **SQL (PostgreSQL)** | Business queries on structured data |
| **Git / GitHub** | Version control |

---

## 🚀 Getting Started

```bash
# Clone the repo
git clone https://github.com/Eswarmahendraj/flipkart-product-analytics.git
cd flipkart-product-analytics

# Install dependencies
pip install -r requirements.txt

# Run the full analysis (generates all charts)
python flipkart_analysis.py
```

---

## 📈 Visualisations

### 1. Category Performance
![Category Performance](visualizations/01_category_performance.png)

### 2. Discount Analysis
![Discount Analysis](visualizations/02_discount_analysis.png)

### 3. Brand Performance
![Brand Performance](visualizations/03_brand_performance.png)

### 4. Price Segmentation
![Price Segmentation](visualizations/04_price_segmentation.png)

### 5. Rating Insights
![Rating Insights](visualizations/05_rating_insights.png)

---

## 👤 Author

**Eswar Mahendra Jakkamsetti**  
Senior Data Analyst | SQL · Python · Power BI · Tableau  
📧 eswarmahendraj@gmail.com | 🐙 [github.com/Eswarmahendraj](https://github.com/Eswarmahendraj)

---

## 📄 Dataset Source

[Flipkart E-commerce Dataset – Kaggle](https://www.kaggle.com/datasets/atharvjairath/flipkart-ecommerce-dataset)  
*20,000 real product listings crawled from Flipkart.com*
