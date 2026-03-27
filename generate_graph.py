"""
generate_graph.py
-----------------
Analyzes sales data from the StatBot CSV files and saves
a comprehensive multi-panel matplotlib chart as "graph .png".
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os

# ── 1. Load Data ─────────────────────────────────────────────────────────────
CSV_PATH = os.path.join(os.path.dirname(__file__), "media", "a.csv")
df = pd.read_csv(CSV_PATH)
df['Date'] = pd.to_datetime(df['Date'])
df['Day'] = df['Date'].dt.strftime('%b %d')

print(f"✅ Loaded dataset: {df.shape[0]} rows × {df.shape[1]} columns")
print(df.to_string(index=False))

# ── 2. Aggregations ───────────────────────────────────────────────────────────
sales_by_product = df.groupby('Product')['Sales'].sum().sort_values(ascending=False)
sales_by_region  = df.groupby('Region')['Sales'].sum().sort_values(ascending=False)
sales_by_day     = df.groupby('Day')['Sales'].sum()

# ── 3. Colour Palette ─────────────────────────────────────────────────────────
PALETTE   = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#3b82f6']
BG_DARK   = '#0f172a'
PANEL_BG  = '#1e293b'
TEXT_CLR  = '#f1f5f9'
GRID_CLR  = '#334155'

# ── 4. Figure Layout ──────────────────────────────────────────────────────────
fig = plt.figure(figsize=(16, 10), facecolor=BG_DARK)
fig.suptitle(
    "📊 StatBot Sales Analysis Dashboard",
    fontsize=22, fontweight='bold', color=TEXT_CLR,
    y=0.97
)

gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.50, wspace=0.40)

axes = {
    'bar_prod':  fig.add_subplot(gs[0, 0]),   # Sales by Product (bar)
    'bar_reg':   fig.add_subplot(gs[0, 1]),   # Sales by Region  (bar)
    'pie':       fig.add_subplot(gs[0, 2]),   # Product share    (pie)
    'line':      fig.add_subplot(gs[1, :2]),  # Daily sales trend (line)
    'hbar':      fig.add_subplot(gs[1, 2]),   # Horizontal bar
}

def style_ax(ax, title):
    ax.set_facecolor(PANEL_BG)
    ax.set_title(title, color=TEXT_CLR, fontsize=11, fontweight='bold', pad=10)
    ax.tick_params(colors=TEXT_CLR, labelsize=8)
    ax.spines[:].set_color(GRID_CLR)
    ax.yaxis.grid(True, color=GRID_CLR, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)

# ── 4a. Bar – Sales by Product ────────────────────────────────────────────────
ax = axes['bar_prod']
bars = ax.bar(sales_by_product.index, sales_by_product.values,
              color=PALETTE[:len(sales_by_product)], edgecolor='none', width=0.55)
style_ax(ax, "Total Sales by Product")
ax.set_xlabel("Product", color=TEXT_CLR, fontsize=9)
ax.set_ylabel("Sales (₹)", color=TEXT_CLR, fontsize=9)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 500,
            f"₹{bar.get_height():,.0f}", ha='center', va='bottom',
            color=TEXT_CLR, fontsize=8, fontweight='bold')

# ── 4b. Bar – Sales by Region ─────────────────────────────────────────────────
ax = axes['bar_reg']
bars2 = ax.bar(sales_by_region.index, sales_by_region.values,
               color=PALETTE[1:1+len(sales_by_region)], edgecolor='none', width=0.55)
style_ax(ax, "Total Sales by Region")
ax.set_xlabel("Region", color=TEXT_CLR, fontsize=9)
ax.set_ylabel("Sales (₹)", color=TEXT_CLR, fontsize=9)
for bar in bars2:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 500,
            f"₹{bar.get_height():,.0f}", ha='center', va='bottom',
            color=TEXT_CLR, fontsize=8, fontweight='bold')

# ── 4c. Pie – Product Share ───────────────────────────────────────────────────
ax = axes['pie']
ax.set_facecolor(PANEL_BG)
wedges, texts, autotexts = ax.pie(
    sales_by_product.values,
    labels=sales_by_product.index,
    autopct='%1.1f%%',
    colors=PALETTE[:len(sales_by_product)],
    startangle=140,
    wedgeprops=dict(edgecolor=BG_DARK, linewidth=2)
)
for t in texts:
    t.set_color(TEXT_CLR); t.set_fontsize(9)
for at in autotexts:
    at.set_color(BG_DARK); at.set_fontsize(8); at.set_fontweight('bold')
ax.set_title("Product Revenue Share", color=TEXT_CLR, fontsize=11,
             fontweight='bold', pad=10)

# ── 4d. Line – Daily Sales Trend ──────────────────────────────────────────────
ax = axes['line']
style_ax(ax, "Daily Sales Trend")
ax.plot(sales_by_day.index, sales_by_day.values,
        color='#6366f1', linewidth=2.5, marker='o', markersize=7,
        markerfacecolor='#f59e0b', markeredgewidth=1.5, markeredgecolor='white')
ax.fill_between(sales_by_day.index, sales_by_day.values,
                alpha=0.15, color='#6366f1')
for xi, yi in zip(sales_by_day.index, sales_by_day.values):
    ax.text(xi, yi + 400, f"₹{yi:,.0f}", ha='center', va='bottom',
            color=TEXT_CLR, fontsize=8)
ax.set_xlabel("Date", color=TEXT_CLR, fontsize=9)
ax.set_ylabel("Sales (₹)", color=TEXT_CLR, fontsize=9)

# ── 4e. Horizontal Bar – Region breakdown ─────────────────────────────────────
ax = axes['hbar']
ax.set_facecolor(PANEL_BG)
hbars = ax.barh(sales_by_region.index, sales_by_region.values,
                color=PALETTE[2:2+len(sales_by_region)], edgecolor='none', height=0.55)
ax.set_title("Region Revenue Breakdown", color=TEXT_CLR, fontsize=11,
             fontweight='bold', pad=10)
ax.tick_params(colors=TEXT_CLR, labelsize=8)
ax.spines[:].set_color(GRID_CLR)
ax.xaxis.grid(True, color=GRID_CLR, linestyle='--', alpha=0.5)
ax.set_axisbelow(True)
ax.set_xlabel("Sales (₹)", color=TEXT_CLR, fontsize=9)
for bar in hbars:
    ax.text(bar.get_width() + 200, bar.get_y() + bar.get_height() / 2,
            f"₹{bar.get_width():,.0f}", va='center', color=TEXT_CLR,
            fontsize=8, fontweight='bold')

# ── 5. Footer ─────────────────────────────────────────────────────────────────
fig.text(0.5, 0.01,
         f"Source: {os.path.basename(CSV_PATH)}  •  Rows: {len(df)}  •  Generated by StatBot",
         ha='center', color=GRID_CLR, fontsize=8)

# ── 6. Save ───────────────────────────────────────────────────────────────────
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "graph .png")
plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight', facecolor=BG_DARK)
plt.close()

print(f"\n✅ Graph saved to: {OUTPUT_PATH}")
