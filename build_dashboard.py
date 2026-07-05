import pandas as pd
import numpy as np
import re
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.chart.label import DataLabelList

# ── Colours ──────────────────────────────────────────────────────────────────
FK_BLUE   = "2874F0"
FK_YELLOW = "FFD200"
FK_ORANGE = "FB641B"
DARK_BG   = "1A1A2E"
HEADER_BG = "16213E"
WHITE     = "FFFFFF"
LIGHT_BG  = "F0F4FF"
MID_BG    = "E8F0FE"
GREY_TXT  = "555555"
GREEN     = "1E8449"
RED       = "C0392B"

def fill(hex_col): return PatternFill("solid", fgColor=hex_col)
def font(bold=False, color="000000", size=11, italic=False):
    return Font(bold=bold, color=color, size=size, italic=italic, name="Arial")
def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)
def thin_border():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)
def bottom_border():
    s = Side(style="medium", color=FK_BLUE)
    return Border(bottom=s)

def set_row(ws, row, values, bold=False, bg=None, fg="000000", size=11,
            h_align="left", wrap=False, italic=False, border=False):
    for col, val in enumerate(values, 1):
        c = ws.cell(row=row, column=col, value=val)
        c.font = Font(bold=bold, color=fg, size=size, italic=italic, name="Arial")
        c.alignment = Alignment(horizontal=h_align, vertical="center", wrap_text=wrap)
        if bg:  c.fill = fill(bg)
        if border: c.border = thin_border()

def header_row(ws, row, values, bg=FK_BLUE, fg=WHITE):
    set_row(ws, row, values, bold=True, bg=bg, fg=fg, size=11, h_align="center", border=True)

def data_row(ws, row, values, bg=None, border=True):
    set_row(ws, row, values, bg=bg or (LIGHT_BG if row % 2 == 0 else WHITE),
            border=border, size=10)

def col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def merge_title(ws, row, text, col_span, bg=DARK_BG, fg=WHITE, size=14):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=col_span)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(bold=True, color=fg, size=size, name="Arial")
    c.fill = fill(bg)
    c.alignment = align("center", "center")
    ws.row_dimensions[row].height = 30

# ── Load & clean data ─────────────────────────────────────────────────────────
df = pd.read_csv('data/flipkart_ecommerce_sample.csv')

def extract_cat(tree):
    try:
        return re.findall(r'"([^"]+)"', str(tree))[0].split(' >> ')[0].strip()
    except: return 'Unknown'

df['category'] = df['product_category_tree'].apply(extract_cat)
df['retail_price']     = pd.to_numeric(df['retail_price'],     errors='coerce')
df['discounted_price'] = pd.to_numeric(df['discounted_price'], errors='coerce')
d = df.dropna(subset=['retail_price','discounted_price']).copy()
d['discount_pct'] = ((d['retail_price'] - d['discounted_price']) / d['retail_price'] * 100).clip(0,99).round(1)

def parse_rat(r):
    try:
        v = float(r); return v if 1 <= v <= 5 else np.nan
    except: return np.nan
d['rating'] = d['product_rating'].apply(parse_rat)
d['is_fka'] = d['is_FK_Advantage_product'].astype(str).str.upper() == 'TRUE'

# Aggregated tables
cat = (d.groupby('category').agg(
    Products=('uniq_id','count'),
    Avg_Retail=('retail_price','mean'),
    Avg_Price=('discounted_price','mean'),
    Avg_Discount=('discount_pct','mean'),
    FK_Adv=('is_fka','sum')
).query('Products >= 50').sort_values('Products', ascending=False).head(15).reset_index())
cat.columns = ['Category','Products','Avg Retail (₹)','Avg Price (₹)','Avg Discount (%)','FK Advantage']
cat['Avg Savings (₹)'] = (cat['Avg Retail (₹)'] - cat['Avg Price (₹)']).round(0)
for col in ['Avg Retail (₹)','Avg Price (₹)','Avg Discount (%)','Avg Savings (₹)']:
    cat[col] = cat[col].round(1)

brand = (d.dropna(subset=['brand']).groupby('brand').agg(
    Products=('uniq_id','count'),
    Avg_Price=('discounted_price','mean'),
    Avg_Discount=('discount_pct','mean'),
    FK_Adv=('is_fka','sum')
).query('Products >= 20').sort_values('Products', ascending=False).head(15).reset_index())
brand.columns = ['Brand','Products','Avg Price (₹)','Avg Discount (%)','FK Advantage']
for col in ['Avg Price (₹)','Avg Discount (%)']: brand[col] = brand[col].round(1)

disc_labels = ['0–10%','10–25%','25–50%','50–75%','75–100%']
disc_bins   = pd.cut(d['discount_pct'], bins=[0,10,25,50,75,100], labels=disc_labels)
disc_tbl    = disc_bins.value_counts().sort_index().reset_index()
disc_tbl.columns = ['Discount Range','Product Count']
disc_tbl['% of Total'] = (disc_tbl['Product Count'] / disc_tbl['Product Count'].sum() * 100).round(1)

seg_labels = ['Budget (< ₹500)','Mid-range (₹500–2K)','Premium (₹2K–10K)','Luxury (> ₹10K)']
seg_bins   = pd.cut(d['discounted_price'], bins=[0,500,2000,10000,np.inf], labels=seg_labels)
seg_tbl    = (d.groupby(seg_bins, observed=True).agg(
    Products=('uniq_id','count'),
    Avg_Discount=('discount_pct','mean'),
    Avg_Rating=('rating','mean'),
    FK_Adv_Pct=('is_fka','mean')
).reset_index())
seg_tbl.columns = ['Price Segment','Products','Avg Discount (%)','Avg Rating','FK Adv %']
for col in ['Avg Discount (%)','Avg Rating']: seg_tbl[col] = seg_tbl[col].round(2)
seg_tbl['FK Adv %'] = (seg_tbl['FK Adv %'] * 100).round(1)

# Summary KPIs
total_products   = len(d)
total_categories = d['category'].nunique()
total_brands     = d['brand'].nunique()
avg_retail       = round(d['retail_price'].mean(), 0)
avg_final        = round(d['discounted_price'].mean(), 0)
avg_discount     = round(d['discount_pct'].mean(), 1)
max_discount     = round(d['discount_pct'].max(), 1)
fka_count        = int(d['is_fka'].sum())
rated_count      = int(d['rating'].notna().sum())
avg_rating       = round(d['rating'].mean(), 2)

# ── Build workbook ─────────────────────────────────────────────────────────────
wb = Workbook()

# ═══════════════════════════════════════════════════════
# Sheet 1: DASHBOARD
# ═══════════════════════════════════════════════════════
ws = wb.active
ws.title = "📊 Dashboard"
ws.sheet_view.showGridLines = False
ws.row_dimensions[1].height = 45

# Top banner
ws.merge_cells('A1:J1')
c = ws['A1']
c.value = "🛒  FLIPKART PRODUCT ANALYTICS DASHBOARD"
c.font  = Font(bold=True, color=WHITE, size=18, name="Arial")
c.fill  = fill(DARK_BG)
c.alignment = align("center", "center")

ws.merge_cells('A2:J2')
c = ws['A2']
c.value = "Real Flipkart data  •  20,002 products  •  266 categories  •  3,499 brands"
c.font  = Font(italic=True, color="AAAAAA", size=10, name="Arial")
c.fill  = fill(DARK_BG)
c.alignment = align("center", "center")
ws.row_dimensions[2].height = 20

ws.row_dimensions[3].height = 12

# KPI cards row (row 4-7)
kpis = [
    ("Total Products", f"{total_products:,}", FK_BLUE, WHITE),
    ("Categories",     str(total_categories), FK_ORANGE, WHITE),
    ("Brands",         f"{total_brands:,}", "1E8449", WHITE),
    ("Avg Discount",   f"{avg_discount}%", "8E44AD", WHITE),
    ("Avg Final Price",f"₹{avg_final:,.0f}", "2C3E50", WHITE),
]
col_starts = [1, 3, 5, 7, 9]
for (label, value, bg, fg), cs in zip(kpis, col_starts):
    ce = cs + 1
    ws.merge_cells(start_row=4, start_column=cs, end_row=4, end_column=ce)
    ws.merge_cells(start_row=5, start_column=cs, end_row=5, end_column=ce)
    ws.merge_cells(start_row=6, start_column=cs, end_row=6, end_column=ce)
    for r in [4,5,6]:
        for cc in range(cs, ce+1):
            ws.cell(row=r, column=cc).fill = fill(bg)
    c = ws.cell(row=4, column=cs, value=label)
    c.font = Font(bold=False, color=fg, size=10, name="Arial")
    c.fill = fill(bg); c.alignment = align("center","center")
    c = ws.cell(row=5, column=cs, value=value)
    c.font = Font(bold=True, color=fg, size=20, name="Arial")
    c.fill = fill(bg); c.alignment = align("center","center")
    ws.row_dimensions[4].height = 20
    ws.row_dimensions[5].height = 35
    ws.row_dimensions[6].height = 8

ws.row_dimensions[7].height = 15

# Section: Top Categories Table (rows 8–25)
merge_title(ws, 8, "TOP 15 CATEGORIES BY PRODUCT COUNT", 10, bg=HEADER_BG)
hdrs = ['Category','Products','Avg Retail (₹)','Avg Price (₹)','Avg Discount (%)','Avg Savings (₹)']
for ci, h in enumerate(hdrs, 1):
    c = ws.cell(row=9, column=ci, value=h)
    c.font = Font(bold=True, color=WHITE, size=10, name="Arial")
    c.fill = fill(FK_BLUE); c.alignment = align("center","center"); c.border = thin_border()

for ri, row in cat.iterrows():
    r = 10 + ri
    bg = LIGHT_BG if ri % 2 == 0 else WHITE
    vals = [row['Category'], row['Products'],
            f"₹{row['Avg Retail (₹)']:,.0f}", f"₹{row['Avg Price (₹)']:,.0f}",
            f"{row['Avg Discount (%)']:.1f}%", f"₹{row['Avg Savings (₹)']:,.0f}"]
    for ci, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=ci, value=val)
        c.fill = fill(bg); c.border = thin_border()
        c.font = Font(size=10, name="Arial")
        c.alignment = align("center" if ci > 1 else "left", "center")

ws.row_dimensions[9].height = 22
for r in range(10, 25): ws.row_dimensions[r].height = 18

col_widths(ws, [28,12,16,14,16,15,12,12,12,12])

# ═══════════════════════════════════════════════════════
# Sheet 2: CATEGORY ANALYSIS
# ═══════════════════════════════════════════════════════
ws2 = wb.create_sheet("📁 Category Analysis")
ws2.sheet_view.showGridLines = False
merge_title(ws2, 1, "CATEGORY PERFORMANCE ANALYSIS", 7, bg=DARK_BG)

hdrs2 = ['Category','Products','Avg Retail (₹)','Avg Price (₹)','Avg Discount (%)','Avg Savings (₹)','FK Advantage']
header_row(ws2, 2, hdrs2)
ws2.row_dimensions[2].height = 22

for ri, row in cat.iterrows():
    r = 3 + ri
    bg = LIGHT_BG if ri % 2 == 0 else WHITE
    vals = [row['Category'], row['Products'],
            row['Avg Retail (₹)'], row['Avg Price (₹)'],
            row['Avg Discount (%)']/100, row['Avg Savings (₹)'], int(row['FK Advantage'])]
    for ci, val in enumerate(vals, 1):
        c = ws2.cell(row=r, column=ci, value=val)
        c.fill = fill(bg); c.border = thin_border()
        c.font = Font(size=10, name="Arial")
        c.alignment = align("center" if ci > 1 else "left", "center")
        if ci in [3,4,6]:
            c.number_format = '₹#,##0'
        elif ci == 5:
            c.number_format = '0.0%'
    ws2.row_dimensions[r].height = 18

col_widths(ws2, [30,12,16,14,16,15,14])

# Bar chart – Products per category
chart1 = BarChart()
chart1.type = "bar"; chart1.grouping = "clustered"
chart1.title = "Products per Category (Top 15)"
chart1.y_axis.title = "Category"; chart1.x_axis.title = "Products"
chart1.style = 2; chart1.width = 22; chart1.height = 14
data_ref   = Reference(ws2, min_col=2, min_row=2, max_row=2+len(cat))
cats_ref   = Reference(ws2, min_col=1, min_row=3, max_row=2+len(cat))
chart1.add_data(data_ref, titles_from_data=True)
chart1.set_categories(cats_ref)
chart1.series[0].graphicalProperties.solidFill = FK_BLUE
ws2.add_chart(chart1, "I2")

# Bar chart – Avg Discount %
chart2 = BarChart()
chart2.type = "bar"; chart2.grouping = "clustered"
chart2.title = "Average Discount % by Category"
chart2.y_axis.title = "Category"; chart2.x_axis.title = "Avg Discount %"
chart2.style = 2; chart2.width = 22; chart2.height = 14
data_ref2  = Reference(ws2, min_col=5, min_row=2, max_row=2+len(cat))
chart2.add_data(data_ref2, titles_from_data=True)
chart2.set_categories(cats_ref)
chart2.series[0].graphicalProperties.solidFill = FK_ORANGE
ws2.add_chart(chart2, "I21")

# ═══════════════════════════════════════════════════════
# Sheet 3: DISCOUNT ANALYSIS
# ═══════════════════════════════════════════════════════
ws3 = wb.create_sheet("💰 Discount Analysis")
ws3.sheet_view.showGridLines = False
merge_title(ws3, 1, "DISCOUNT DISTRIBUTION ANALYSIS", 4, bg=DARK_BG)

header_row(ws3, 2, ['Discount Range','Product Count','% of Total','Cumulative %'])
ws3.row_dimensions[2].height = 22

cumsum = 0
for ri, row in disc_tbl.iterrows():
    r = 3 + ri
    bg = LIGHT_BG if ri % 2 == 0 else WHITE
    cumsum += row['% of Total']
    vals = [row['Discount Range'], row['Product Count'],
            row['% of Total']/100, cumsum/100]
    for ci, val in enumerate(vals, 1):
        c = ws3.cell(row=r, column=ci, value=val)
        c.fill = fill(bg); c.border = thin_border()
        c.font = Font(size=10, name="Arial")
        c.alignment = align("center", "center")
        if ci in [3,4]: c.number_format = '0.0%'
        if ci == 2:     c.number_format = '#,##0'
    ws3.row_dimensions[r].height = 20

# Summary stats
ws3.row_dimensions[9].height = 15
merge_title(ws3, 10, "KEY DISCOUNT METRICS", 4, bg=HEADER_BG, size=12)
metrics = [
    ("Average Discount", f"{avg_discount}%"),
    ("Max Discount", f"{max_discount}%"),
    ("Avg Retail Price", f"₹{avg_retail:,.0f}"),
    ("Avg Final Price", f"₹{avg_final:,.0f}"),
    ("Avg Savings", f"₹{avg_retail - avg_final:,.0f}"),
    ("FK Advantage Products", f"{fka_count:,} ({fka_count/total_products*100:.1f}%)"),
]
for mi, (label, val) in enumerate(metrics):
    r = 11 + mi
    for ci, v in enumerate([label, val], 1):
        c = ws3.cell(row=r, column=ci, value=v)
        c.fill = fill(LIGHT_BG if mi % 2 == 0 else WHITE)
        c.border = thin_border()
        c.font = Font(size=10, bold=(ci==1), name="Arial")
        c.alignment = align("center","center")
    ws3.row_dimensions[r].height = 20

col_widths(ws3, [20,16,14,14])

# Pie chart – discount distribution
pie = PieChart()
pie.title = "Products by Discount Range"
pie.style = 10; pie.width = 18; pie.height = 14
pie_data = Reference(ws3, min_col=2, min_row=2, max_row=7)
pie_cats = Reference(ws3, min_col=1, min_row=3, max_row=7)
pie.add_data(pie_data, titles_from_data=True)
pie.set_categories(pie_cats)
pie.dataLabels = DataLabelList()
pie.dataLabels.showPercent = True
pie.dataLabels.showCatName = True
ws3.add_chart(pie, "F2")

# Bar chart – discount range
bar3 = BarChart()
bar3.title = "Product Count by Discount Range"
bar3.x_axis.title = "Discount Range"; bar3.y_axis.title = "Products"
bar3.style = 2; bar3.width = 18; bar3.height = 12
bar3_data = Reference(ws3, min_col=2, min_row=2, max_row=7)
bar3.add_data(bar3_data, titles_from_data=True)
bar3.set_categories(pie_cats)
bar3.series[0].graphicalProperties.solidFill = FK_BLUE
ws3.add_chart(bar3, "F20")

# ═══════════════════════════════════════════════════════
# Sheet 4: BRAND PERFORMANCE
# ═══════════════════════════════════════════════════════
ws4 = wb.create_sheet("🏷️ Brand Performance")
ws4.sheet_view.showGridLines = False
merge_title(ws4, 1, "BRAND PERFORMANCE ANALYSIS (Top 15 Brands, min 20 products)", 6, bg=DARK_BG)

header_row(ws4, 2, ['Brand','Products','Avg Price (₹)','Avg Discount (%)','FK Advantage','FK Adv %'])
ws4.row_dimensions[2].height = 22

for ri, row in brand.iterrows():
    r = 3 + ri
    bg = LIGHT_BG if ri % 2 == 0 else WHITE
    fka_pct = row['FK Advantage'] / row['Products'] * 100
    vals = [row['Brand'], row['Products'], row['Avg Price (₹)'],
            row['Avg Discount (%)']/100, int(row['FK Advantage']), fka_pct/100]
    for ci, val in enumerate(vals, 1):
        c = ws4.cell(row=r, column=ci, value=val)
        c.fill = fill(bg); c.border = thin_border()
        c.font = Font(size=10, name="Arial")
        c.alignment = align("center" if ci > 1 else "left", "center")
        if ci == 3: c.number_format = '₹#,##0'
        if ci in [4,6]: c.number_format = '0.0%'
    ws4.row_dimensions[r].height = 18

col_widths(ws4, [25,12,15,16,14,12])

b4 = BarChart()
b4.type = "bar"; b4.title = "Top 15 Brands by Product Count"
b4.y_axis.title = "Brand"; b4.x_axis.title = "Products"
b4.style = 2; b4.width = 20; b4.height = 14
b4.add_data(Reference(ws4, min_col=2, min_row=2, max_row=2+len(brand)), titles_from_data=True)
b4.set_categories(Reference(ws4, min_col=1, min_row=3, max_row=2+len(brand)))
b4.series[0].graphicalProperties.solidFill = FK_BLUE
ws4.add_chart(b4, "H2")

b4b = BarChart()
b4b.type = "bar"; b4b.title = "Top 15 Brands by Avg Discount %"
b4b.y_axis.title = "Brand"; b4b.x_axis.title = "Avg Discount %"
b4b.style = 2; b4b.width = 20; b4b.height = 14
b4b.add_data(Reference(ws4, min_col=4, min_row=2, max_row=2+len(brand)), titles_from_data=True)
b4b.set_categories(Reference(ws4, min_col=1, min_row=3, max_row=2+len(brand)))
b4b.series[0].graphicalProperties.solidFill = FK_ORANGE
ws4.add_chart(b4b, "H20")

# ═══════════════════════════════════════════════════════
# Sheet 5: PRICE SEGMENTATION
# ═══════════════════════════════════════════════════════
ws5 = wb.create_sheet("💎 Price Segmentation")
ws5.sheet_view.showGridLines = False
merge_title(ws5, 1, "PRICE SEGMENTATION ANALYSIS", 6, bg=DARK_BG)

header_row(ws5, 2, ['Price Segment','Products','% of Total','Avg Discount (%)','Avg Rating','FK Adv %'])
ws5.row_dimensions[2].height = 22

total_p = seg_tbl['Products'].sum()
for ri, row in seg_tbl.iterrows():
    r = 3 + ri
    bg = LIGHT_BG if ri % 2 == 0 else WHITE
    pct = row['Products'] / total_p
    rating = row['Avg Rating'] if not np.isnan(row['Avg Rating']) else "N/A"
    vals = [row['Price Segment'], row['Products'], pct,
            row['Avg Discount (%)']/100, rating, row['FK Adv %']/100]
    for ci, val in enumerate(vals, 1):
        c = ws5.cell(row=r, column=ci, value=val)
        c.fill = fill(bg); c.border = thin_border()
        c.font = Font(size=10, name="Arial")
        c.alignment = align("center" if ci > 1 else "left", "center")
        if ci in [3,4,6]: c.number_format = '0.0%'
        if ci == 2: c.number_format = '#,##0'
    ws5.row_dimensions[r].height = 22

col_widths(ws5, [25,12,12,16,12,12])

pie5 = PieChart()
pie5.title = "Product Distribution by Price Segment"
pie5.style = 10; pie5.width = 18; pie5.height = 14
pie5.add_data(Reference(ws5, min_col=2, min_row=2, max_row=6), titles_from_data=True)
pie5.set_categories(Reference(ws5, min_col=1, min_row=3, max_row=6))
pie5.dataLabels = DataLabelList()
pie5.dataLabels.showPercent = True
ws5.add_chart(pie5, "H2")

b5 = BarChart()
b5.title = "Avg Discount % by Price Segment"
b5.x_axis.title = "Segment"; b5.y_axis.title = "Avg Discount %"
b5.style = 2; b5.width = 18; b5.height = 12
b5.add_data(Reference(ws5, min_col=4, min_row=2, max_row=6), titles_from_data=True)
b5.set_categories(Reference(ws5, min_col=1, min_row=3, max_row=6))
b5.series[0].graphicalProperties.solidFill = "1E8449"
ws5.add_chart(b5, "H20")

# ── Save ──────────────────────────────────────────────────────────────────────
out = "Flipkart_Analytics_Dashboard.xlsx"
wb.save(out)
print(f"✅ Saved: {out}")
