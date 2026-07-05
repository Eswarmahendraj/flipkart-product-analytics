"""
Flipkart E-Commerce Product Analytics
======================================
Analyses:
  1. Category Performance   - product count, avg price, avg discount
  2. Discount Analysis      - discount % distribution & top discounted categories
  3. Brand Performance      - top brands by volume, pricing, FK Advantage
  4. Price Segmentation     - budget / mid-range / premium breakdown
  5. Rating Insights        - what correlates with higher ratings
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings, re, os

warnings.filterwarnings('ignore')

# ── Styling ──────────────────────────────────────────────────────────────────
FLIPKART_BLUE  = '#2874F0'
FLIPKART_YELLOW = '#FFD200'
ACCENT         = '#FB641B'
palette        = [FLIPKART_BLUE, FLIPKART_YELLOW, ACCENT, '#00B9F5', '#4CAF50', '#9C27B0']

plt.rcParams.update({
    'figure.facecolor': 'white', 'axes.facecolor': '#F8F9FA',
    'axes.spines.top': False, 'axes.spines.right': False,
    'font.family': 'DejaVu Sans', 'axes.titlesize': 14, 'axes.titleweight': 'bold'
})

OUT = 'visualizations'
os.makedirs(OUT, exist_ok=True)

# ── Load & Clean ─────────────────────────────────────────────────────────────
df = pd.read_csv('data/flipkart_ecommerce_sample.csv')

# Extract top-level category
def extract_category(tree):
    try:
        return re.findall(r'"([^"]+)"', str(tree))[0].split(' >> ')[0].strip()
    except:
        return 'Unknown'

df['category'] = df['product_category_tree'].apply(extract_category)

# Clean prices
df['retail_price']     = pd.to_numeric(df['retail_price'],     errors='coerce')
df['discounted_price'] = pd.to_numeric(df['discounted_price'], errors='coerce')
df_priced = df.dropna(subset=['retail_price','discounted_price']).copy()

# Discount %
df_priced['discount_pct'] = ((df_priced['retail_price'] - df_priced['discounted_price'])
                              / df_priced['retail_price'] * 100).round(1)
df_priced['discount_pct'] = df_priced['discount_pct'].clip(0, 99)

# Clean ratings
def parse_rating(r):
    try:
        v = float(r)
        return v if 1 <= v <= 5 else np.nan
    except:
        return np.nan

df_priced['rating'] = df_priced['product_rating'].apply(parse_rating)

# Price segments
bins   = [0, 500, 2000, 10000, np.inf]
labels = ['Budget (< ₹500)', 'Mid-range (₹500–2K)', 'Premium (₹2K–10K)', 'Luxury (> ₹10K)']
df_priced['price_segment'] = pd.cut(df_priced['discounted_price'], bins=bins, labels=labels)

df_priced['is_FK_Advantage'] = df_priced['is_FK_Advantage_product'].astype(str).str.upper() == 'TRUE'

print(f"✅ Loaded {len(df):,} products | {len(df_priced):,} with prices | {df['category'].nunique()} categories")

# ── 1. Category Performance ───────────────────────────────────────────────────
print("\n📊 1. Category Performance...")
cat_stats = (df_priced.groupby('category')
             .agg(product_count=('uniq_id','count'),
                  avg_retail=('retail_price','mean'),
                  avg_discounted=('discounted_price','mean'),
                  avg_discount_pct=('discount_pct','mean'))
             .query('product_count >= 50')
             .sort_values('product_count', ascending=False)
             .head(15).reset_index())
cat_stats['avg_savings'] = cat_stats['avg_retail'] - cat_stats['avg_discounted']

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle('Flipkart – Category Performance Dashboard', fontsize=16, fontweight='bold', y=1.01)

# Product count
ax = axes[0]
bars = ax.barh(cat_stats['category'][::-1], cat_stats['product_count'][::-1],
               color=FLIPKART_BLUE, edgecolor='white')
ax.set_xlabel('Number of Products')
ax.set_title('Top 15 Categories by Product Count')
for bar in bars:
    ax.text(bar.get_width() + 20, bar.get_y() + bar.get_height()/2,
            f'{int(bar.get_width()):,}', va='center', fontsize=9)

# Avg discount %
ax = axes[1]
sorted_cat = cat_stats.sort_values('avg_discount_pct', ascending=False)
colors = [ACCENT if v > 30 else FLIPKART_BLUE for v in sorted_cat['avg_discount_pct'][::-1]]
bars = ax.barh(sorted_cat['category'][::-1], sorted_cat['avg_discount_pct'][::-1], color=colors)
ax.set_xlabel('Average Discount (%)')
ax.set_title('Average Discount % by Category')
ax.axvline(30, color='gray', linestyle='--', alpha=0.5, label='30% threshold')
for bar in bars:
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f'{bar.get_width():.1f}%', va='center', fontsize=9)

plt.tight_layout()
plt.savefig(f'{OUT}/01_category_performance.png', dpi=150, bbox_inches='tight')
plt.close()
print("   Saved 01_category_performance.png")

# ── 2. Discount Analysis ──────────────────────────────────────────────────────
print("📊 2. Discount Analysis...")
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Flipkart – Discount Analysis', fontsize=16, fontweight='bold')

# Distribution
ax = axes[0]
ax.hist(df_priced['discount_pct'], bins=30, color=FLIPKART_BLUE, edgecolor='white', alpha=0.85)
ax.axvline(df_priced['discount_pct'].median(), color=ACCENT, linestyle='--', linewidth=2,
           label=f"Median: {df_priced['discount_pct'].median():.1f}%")
ax.set_xlabel('Discount (%)')
ax.set_ylabel('Number of Products')
ax.set_title('Distribution of Discounts')
ax.legend()

# Discount buckets
ax = axes[1]
buckets = pd.cut(df_priced['discount_pct'],
                 bins=[0,10,25,50,75,100],
                 labels=['0–10%','10–25%','25–50%','50–75%','75–100%'])
bucket_counts = buckets.value_counts().sort_index()
bars = ax.bar(bucket_counts.index, bucket_counts.values,
              color=[FLIPKART_BLUE, FLIPKART_BLUE, ACCENT, ACCENT, '#C62828'],
              edgecolor='white')
ax.set_xlabel('Discount Range')
ax.set_ylabel('Number of Products')
ax.set_title('Products by Discount Range')
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
            f'{int(bar.get_height()):,}', ha='center', fontsize=10)

# Retail vs Discounted price scatter (sample)
ax = axes[2]
sample = df_priced[df_priced['retail_price'] < 20000].sample(min(2000, len(df_priced)), random_state=42)
scatter = ax.scatter(sample['retail_price'], sample['discounted_price'],
                     c=sample['discount_pct'], cmap='RdYlGn_r', alpha=0.5, s=15)
ax.plot([0,20000],[0,20000], 'k--', alpha=0.3, label='No discount line')
plt.colorbar(scatter, ax=ax, label='Discount %')
ax.set_xlabel('Retail Price (₹)')
ax.set_ylabel('Discounted Price (₹)')
ax.set_title('Retail vs Discounted Price')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'₹{x/1000:.0f}K'))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'₹{x/1000:.0f}K'))

plt.tight_layout()
plt.savefig(f'{OUT}/02_discount_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("   Saved 02_discount_analysis.png")

# ── 3. Brand Performance ──────────────────────────────────────────────────────
print("📊 3. Brand Performance...")
brand_stats = (df_priced.dropna(subset=['brand'])
               .groupby('brand')
               .agg(count=('uniq_id','count'),
                    avg_price=('discounted_price','mean'),
                    avg_discount=('discount_pct','mean'),
                    fk_adv_count=('is_FK_Advantage','sum'))
               .query('count >= 20')
               .sort_values('count', ascending=False)
               .head(20).reset_index())
brand_stats['fk_adv_pct'] = (brand_stats['fk_adv_count'] / brand_stats['count'] * 100).round(1)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Flipkart – Brand Performance Dashboard', fontsize=16, fontweight='bold')

# Top brands by product count
ax = axes[0,0]
top10 = brand_stats.head(10)
bars = ax.barh(top10['brand'][::-1], top10['count'][::-1], color=FLIPKART_BLUE)
ax.set_title('Top 10 Brands by Product Count')
ax.set_xlabel('Number of Products')
for bar in bars:
    ax.text(bar.get_width()+2, bar.get_y()+bar.get_height()/2,
            str(int(bar.get_width())), va='center', fontsize=9)

# Avg discount by brand
ax = axes[0,1]
top_disc = brand_stats.sort_values('avg_discount', ascending=False).head(10)
colors = [ACCENT if v > 40 else FLIPKART_BLUE for v in top_disc['avg_discount'][::-1]]
bars = ax.barh(top_disc['brand'][::-1], top_disc['avg_discount'][::-1], color=colors)
ax.set_title('Top 10 Brands by Average Discount')
ax.set_xlabel('Average Discount (%)')
for bar in bars:
    ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
            f'{bar.get_width():.1f}%', va='center', fontsize=9)

# Avg price by brand
ax = axes[1,0]
top_price = brand_stats.sort_values('avg_price', ascending=False).head(10)
bars = ax.barh(top_price['brand'][::-1], top_price['avg_price'][::-1], color='#4CAF50')
ax.set_title('Top 10 Brands by Average Price')
ax.set_xlabel('Average Discounted Price (₹)')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'₹{x:,.0f}'))
for bar in bars:
    ax.text(bar.get_width()+100, bar.get_y()+bar.get_height()/2,
            f'₹{bar.get_width():,.0f}', va='center', fontsize=9)

# FK Advantage products
ax = axes[1,1]
fk_data = df_priced.groupby('is_FK_Advantage').agg(
    count=('uniq_id','count'),
    avg_discount=('discount_pct','mean'),
    avg_rating=('rating','mean')
).reset_index()
fk_data['label'] = fk_data['is_FK_Advantage'].map({True:'FK Advantage', False:'Regular'})
x = np.arange(2)
w = 0.35
bars1 = ax.bar(x - w/2, fk_data['avg_discount'], w, label='Avg Discount %',
               color=FLIPKART_BLUE, edgecolor='white')
ax2 = ax.twinx()
bars2 = ax2.bar(x + w/2, fk_data['avg_rating'], w, label='Avg Rating',
                color=ACCENT, edgecolor='white')
ax.set_xticks(x)
ax.set_xticklabels(fk_data['label'])
ax.set_ylabel('Average Discount (%)', color=FLIPKART_BLUE)
ax2.set_ylabel('Average Rating (1–5)', color=ACCENT)
ax.set_title('FK Advantage vs Regular Products')
ax.legend(loc='upper left'); ax2.legend(loc='upper right')
for bar in bars1: ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
                           f'{bar.get_height():.1f}%', ha='center', fontsize=10)
for bar in bars2: ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.05,
                            f'{bar.get_height():.2f}', ha='center', fontsize=10)

plt.tight_layout()
plt.savefig(f'{OUT}/03_brand_performance.png', dpi=150, bbox_inches='tight')
plt.close()
print("   Saved 03_brand_performance.png")

# ── 4. Price Segmentation ─────────────────────────────────────────────────────
print("📊 4. Price Segmentation...")
seg_stats = (df_priced.groupby('price_segment', observed=True)
             .agg(count=('uniq_id','count'),
                  avg_discount=('discount_pct','mean'),
                  avg_rating=('rating','mean'),
                  fk_adv_pct=('is_FK_Advantage','mean'))
             .reset_index())
seg_stats['fk_adv_pct'] *= 100

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Flipkart – Price Segmentation Analysis', fontsize=16, fontweight='bold')

seg_colors = ['#4CAF50','#2196F3','#FF9800','#9C27B0']

# Pie – product distribution
ax = axes[0]
wedges, texts, autotexts = ax.pie(
    seg_stats['count'], labels=seg_stats['price_segment'],
    autopct='%1.1f%%', colors=seg_colors, startangle=90,
    wedgeprops={'edgecolor':'white', 'linewidth':2})
for at in autotexts: at.set_fontsize(10)
ax.set_title('Product Count by Price Segment')

# Bar – avg discount per segment
ax = axes[1]
bars = ax.bar(range(len(seg_stats)), seg_stats['avg_discount'],
              color=seg_colors, edgecolor='white', width=0.6)
ax.set_xticks(range(len(seg_stats)))
ax.set_xticklabels([s.split('(')[0].strip() for s in seg_stats['price_segment']],
                   rotation=15, ha='right')
ax.set_ylabel('Average Discount (%)')
ax.set_title('Average Discount by Price Segment')
for bar in bars:
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
            f'{bar.get_height():.1f}%', ha='center', fontsize=11, fontweight='bold')

# Bar – FK Advantage % per segment
ax = axes[2]
bars = ax.bar(range(len(seg_stats)), seg_stats['fk_adv_pct'],
              color=seg_colors, edgecolor='white', width=0.6)
ax.set_xticks(range(len(seg_stats)))
ax.set_xticklabels([s.split('(')[0].strip() for s in seg_stats['price_segment']],
                   rotation=15, ha='right')
ax.set_ylabel('FK Advantage Products (%)')
ax.set_title('FK Advantage Share by Price Segment')
for bar in bars:
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.1,
            f'{bar.get_height():.1f}%', ha='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUT}/04_price_segmentation.png', dpi=150, bbox_inches='tight')
plt.close()
print("   Saved 04_price_segmentation.png")

# ── 5. Rating Insights ────────────────────────────────────────────────────────
print("📊 5. Rating Insights...")
rated = df_priced.dropna(subset=['rating'])
print(f"   {len(rated):,} rated products")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Flipkart – Rating Insights', fontsize=16, fontweight='bold')

# Rating distribution
ax = axes[0]
rating_counts = rated['rating'].value_counts().sort_index()
bars = ax.bar(rating_counts.index.astype(str), rating_counts.values,
              color=[FLIPKART_BLUE if r < 4 else ACCENT for r in rating_counts.index],
              edgecolor='white', width=0.7)
ax.set_xlabel('Product Rating')
ax.set_ylabel('Number of Products')
ax.set_title('Rating Distribution\n(Rated Products Only)')
for bar in bars:
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
            str(int(bar.get_height())), ha='center', fontsize=9)

# Rating vs Discount scatter
ax = axes[1]
ax.scatter(rated['discount_pct'], rated['rating'],
           alpha=0.3, s=15, color=FLIPKART_BLUE)
# Trend line
z = np.polyfit(rated['discount_pct'], rated['rating'], 1)
p = np.poly1d(z)
x_line = np.linspace(0, 90, 100)
ax.plot(x_line, p(x_line), color=ACCENT, linewidth=2, label=f'Trend')
ax.set_xlabel('Discount (%)')
ax.set_ylabel('Rating')
ax.set_title('Rating vs Discount %')
ax.legend()
corr = rated['discount_pct'].corr(rated['rating'])
ax.text(0.05, 0.95, f'Correlation: {corr:.3f}', transform=ax.transAxes,
        fontsize=11, va='top', color='darkred')

# Avg rating by category (top 10 with enough rated products)
ax = axes[2]
cat_rating = (rated.groupby('category')
              .agg(count=('rating','count'), avg_rating=('rating','mean'))
              .query('count >= 10')
              .sort_values('avg_rating', ascending=False)
              .head(10).reset_index())
colors = ['#FFD700' if r >= 4 else FLIPKART_BLUE for r in cat_rating['avg_rating'][::-1]]
bars = ax.barh(cat_rating['category'][::-1], cat_rating['avg_rating'][::-1], color=colors)
ax.set_xlabel('Average Rating')
ax.set_title('Top 10 Categories by Rating')
ax.set_xlim(0, 5.5)
for bar in bars:
    ax.text(bar.get_width()+0.05, bar.get_y()+bar.get_height()/2,
            f'{bar.get_width():.2f}★', va='center', fontsize=9)

plt.tight_layout()
plt.savefig(f'{OUT}/05_rating_insights.png', dpi=150, bbox_inches='tight')
plt.close()
print("   Saved 05_rating_insights.png")

# ── Summary Stats ─────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("📋 KEY INSIGHTS SUMMARY")
print("="*60)
print(f"  Total Products Analysed : {len(df):,}")
print(f"  Total Categories        : {df['category'].nunique()}")
print(f"  Total Brands            : {df['brand'].nunique():,}")
print(f"  Avg Retail Price        : ₹{df_priced['retail_price'].mean():,.0f}")
print(f"  Avg Discounted Price    : ₹{df_priced['discounted_price'].mean():,.0f}")
print(f"  Avg Discount            : {df_priced['discount_pct'].mean():.1f}%")
print(f"  Max Discount            : {df_priced['discount_pct'].max():.1f}%")
print(f"  FK Advantage Products   : {df_priced['is_FK_Advantage'].sum():,} ({df_priced['is_FK_Advantage'].mean()*100:.1f}%)")
print(f"  Rated Products          : {len(rated):,} ({len(rated)/len(df)*100:.1f}%)")
print(f"  Avg Rating (rated)      : {rated['rating'].mean():.2f} / 5")
print("="*60)
print("\n✅ All charts saved to visualizations/")
