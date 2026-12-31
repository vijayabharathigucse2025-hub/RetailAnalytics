import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="RetailPulse — Big Data Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling
st.markdown(
    """
    <style>
      .hero-box {
        background: linear-gradient(125deg, #1e1b4b 0%, #312e81 45%, #0e7490 100%);
        color: #ffffff;
        padding: 24px 28px;
        border-radius: 16px;
        margin-bottom: 20px;
      }
      .hero-box h1 { margin: 0 0 6px 0; font-size: 2rem; color: #ffffff; }
      .hero-box p { margin: 0; color: rgba(255,255,255,0.88); font-size: 0.98rem; }
      div[data-testid="stMetric"] {
        background: rgba(99, 102, 241, 0.08);
        border: 1px solid rgba(99, 102, 241, 0.28);
        padding: 14px 16px;
        border-radius: 12px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_results(results_path: Path):
    records = []
    with results_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            key, val = line.split("\t", 1)
            metric, name = key.split("|", 1)
            records.append((metric, name, int(val)))
    df = pd.DataFrame(records, columns=["Metric", "Name", "Value"])
    return df


RESULTS_FILE = Path(__file__).parent / "results.txt"
if not RESULTS_FILE.exists():
    st.error("results.txt not found alongside app.py. Please upload results.txt to your repository.")
    st.stop()

df = load_results(RESULTS_FILE)
get_m = lambda m: df[df["Metric"] == m].copy()

stores = get_m("STORE").sort_values("Value", ascending=False).reset_index(drop=True)
products_qty = get_m("PRODUCT").sort_values("Value", ascending=False).reset_index(drop=True)
products_rev = get_m("PRODUCT_REVENUE").sort_values("Value", ascending=False).reset_index(drop=True)
categories = get_m("CATEGORY").sort_values("Value", ascending=False).reset_index(drop=True)
hourly = get_m("HOUR").sort_values("Name").reset_index(drop=True)
daily = get_m("DAY").sort_values("Name").reset_index(drop=True)
totals = dict(zip(get_m("TOTAL")["Name"], get_m("TOTAL")["Value"]))

total_rev = totals["Revenue"]
total_tx = totals["Transactions"]
avg_store = stores["Value"].mean()
avg_tx = total_rev / total_tx
top_store = stores.iloc[0]
low_store = stores.iloc[-1]
gap_pct = (top_store["Value"] - low_store["Value"]) / low_store["Value"] * 100
top_prod = products_qty.iloc[0]
peak_hr = hourly.loc[hourly["Value"].idxmax()]
low_hr = hourly.loc[hourly["Value"].idxmin()]

daily["Change_Percent"] = daily["Value"].pct_change() * 100
alerts = daily[daily["Change_Percent"] <= -10]

# Sidebar
with st.sidebar:
    st.title("RetailPulse Filters")
    st.caption("Big Data Analytics — Unit I")
    top_n = st.slider("Stores / Products to display", min_value=5, max_value=20, value=10)
    alert_threshold = st.slider("Sales-drop alert threshold (%)", min_value=1, max_value=25, value=10)
    st.divider()
    st.markdown("**Pipeline Details**")
    st.markdown(
        "- **Engine:** Hadoop 3.5.0 Streaming\n"
        "- **Output:** `/retail/output-20261227-164009`\n"
        "- **Block Demo:** 7 blocks @ 1 MiB (`HEALTHY`)\n"
        "- **Stores:** 200 | **Products:** 20 | **Days:** 7"
    )

# Hero Header
st.markdown(
    """
    <div class="hero-box">
      <h1>📊 RetailPulse — Big Data Analytics Dashboard</h1>
      <p>Use Case 1 &bull; 100,000 point-of-sale transactions ingested into HDFS and aggregated via Hadoop Streaming MapReduce (Python).</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# KPI Row
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Transactions", f"{total_tx:,}", f"Avg ₹{avg_tx:,.0f}/txn")
k2.metric("Total Revenue", f"₹{total_rev / 1e7:.2f} Cr", f"₹{total_rev:,}")
k3.metric("Top Store", top_store["Name"], f"+{gap_pct:.1f}% vs low")
k4.metric("Lowest Store", low_store["Name"], f"₹{low_store['Value'] / 1e6:.2f}M")
k5.metric("Top Product", top_prod["Name"], f"{top_prod['Value']:,} units")
k6.metric("Peak Hour", f"{peak_hr['Name']}:00", f"₹{peak_hr['Value'] / 1e7:.2f} Cr")

st.divider()

# Charts Row 1
c1, c2 = st.columns([3, 2])
with c1:
    st.subheader(f"Top {top_n} Stores by Revenue (INR)")
    top_stores_plot = stores.head(top_n).sort_values("Value", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.barh(top_stores_plot["Name"], top_stores_plot["Value"] / 1e6, color="#6366f1")
    ax.set_xlabel("Revenue (INR Millions)")
    ax.bar_label(bars, fmt="₹%.2fM", padding=4, fontsize=8)
    ax.set_xlim(0, top_stores_plot["Value"].max() / 1e6 * 1.18)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with c2:
    st.subheader("Category Revenue Share")
    colors = ["#6366f1", "#06b6d4", "#10b981", "#f59e0b", "#f43f5e"]
    fig, ax = plt.subplots(figsize=(6, 4.2))
    wedges, _, autotexts = ax.pie(
        categories["Value"],
        labels=categories["Name"],
        autopct=lambda p: f"{p:.1f}%" if p >= 3 else "",
        colors=colors,
        startangle=90,
        wedgeprops={"width": 0.42, "edgecolor": "white"},
        textprops={"fontsize": 9},
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontweight("bold")
    ax.set_title(f"Total: ₹{total_rev / 1e7:.2f} Cr", fontsize=10, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Charts Row 2
c3, c4 = st.columns(2)
with c3:
    st.subheader(f"Top {top_n} Best-Selling Products (Units Sold)")
    tp = products_qty.head(top_n)
    fig, ax = plt.subplots(figsize=(7.5, 4))
    bar_colors = ["#f59e0b"] + ["#10b981"] * (len(tp) - 1)
    ax.bar(tp["Name"], tp["Value"], color=bar_colors)
    ax.set_ylabel("Units Sold")
    ax.set_ylim(tp["Value"].min() - 300, tp["Value"].max() + 200)
    plt.xticks(rotation=35, ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with c4:
    st.subheader("Daily Sales Performance (7 Days)")
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(daily["Name"], daily["Value"] / 1e7, marker="o", linewidth=2.5, color="#06b6d4")
    ax.fill_between(daily["Name"], daily["Value"] / 1e7, daily["Value"].min() / 1e7 - 0.3, color="#06b6d4", alpha=0.15)
    ax.set_ylabel("Revenue (INR Crore)")
    plt.xticks(rotation=30, ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Chart Row 3: Hourly
st.subheader("Hourly Revenue Distribution (24-Hour Cycle)")
fig, ax = plt.subplots(figsize=(13, 3.6))
hr_colors = [
    "#10b981" if h == peak_hr["Name"] else ("#f43f5e" if h == low_hr["Name"] else "#6366f1")
    for h in hourly["Name"]
]
ax.bar(hourly["Name"], hourly["Value"] / 1e7, color=hr_colors)
ax.set_ylabel("Revenue (INR Crore)")
ax.set_xlabel("Hour of Day (24h)")
ax.set_ylim(hourly["Value"].min() / 1e7 - 0.35, hourly["Value"].max() / 1e7 + 0.25)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
st.pyplot(fig)
plt.close(fig)
st.caption(
    f"Green = Peak Hour ({peak_hr['Name']}:00, ₹{peak_hr['Value']:,}) | "
    f"Red = Lowest Hour ({low_hr['Name']}:00, ₹{low_hr['Value']:,})"
)

st.divider()

# Interactive Data Explorer
st.subheader("Interactive Data Explorer")
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Top Stores", "Bottom Stores", "All 20 Products", "Daily Sales", "All 200 Stores"]
)
with tab1:
    t = stores.head(top_n)[["Name", "Value"]].rename(columns={"Name": "Store ID", "Value": "Revenue (INR)"}).copy()
    t["vs Avg (%)"] = (t["Revenue (INR)"] - avg_store) / avg_store * 100
    st.dataframe(t.style.format({"Revenue (INR)": "₹{:,.0f}", "vs Avg (%)": "{:+.2f}%"}), use_container_width=True, hide_index=True)

with tab2:
    b = stores.tail(top_n).sort_values("Value")[["Name", "Value"]].rename(columns={"Name": "Store ID", "Value": "Revenue (INR)"}).copy()
    b["vs Avg (%)"] = (b["Revenue (INR)"] - avg_store) / avg_store * 100
    st.dataframe(b.style.format({"Revenue (INR)": "₹{:,.0f}", "vs Avg (%)": "{:+.2f}%"}), use_container_width=True, hide_index=True)

with tab3:
    pm = products_qty[["Name", "Value"]].rename(columns={"Name": "Product", "Value": "Units Sold"}).merge(
        products_rev[["Name", "Value"]].rename(columns={"Name": "Product", "Value": "Revenue (INR)"}),
        on="Product",
    )
    pm["Unit Price (INR)"] = (pm["Revenue (INR)"] / pm["Units Sold"]).round(0)
    st.dataframe(pm.style.format({"Units Sold": "{:,}", "Revenue (INR)": "₹{:,.0f}", "Unit Price (INR)": "₹{:,.0f}"}), use_container_width=True, hide_index=True)

with tab4:
    dd = daily[["Name", "Value", "Change_Percent"]].rename(columns={"Name": "Date", "Value": "Revenue (INR)", "Change_Percent": "DoD Change (%)"})
    st.dataframe(dd.style.format({"Revenue (INR)": "₹{:,.0f}", "DoD Change (%)": "{:+.2f}%"}, na_rep="Baseline"), use_container_width=True, hide_index=True)

with tab5:
    q = st.text_input("Search store ID (e.g., S155):")
    all_s = stores[["Name", "Value"]].rename(columns={"Name": "Store ID", "Value": "Revenue (INR)"}).copy()
    if q:
        all_s = all_s[all_s["Store ID"].str.contains(q.strip(), case=False)]
    st.dataframe(all_s.style.format({"Revenue (INR)": "₹{:,.0f}"}), use_container_width=True, hide_index=True)

st.divider()

# Alerts & Management Decisions
col_a, col_b = st.columns([2, 3])
with col_a:
    st.subheader(f"Sales-Drop Alerts (≥ {alert_threshold}%)")
    dyn_alerts = daily[daily["Change_Percent"] <= -alert_threshold]
    if dyn_alerts.empty:
        st.success(f"No daily sales drop of {alert_threshold}% or more detected across 2026-12-01 to 2026-12-07.")
    else:
        for _, r in dyn_alerts.iterrows():
            st.error(f"ALERT: {r['Name']} declined by {abs(r['Change_Percent']):.2f}%")
    st.info(
        f"**Largest dip:** 2026-12-06 (−1.50%)\n\n"
        f"**Strongest rebound:** 2026-12-07 (+3.41%)"
    )

with col_b:
    st.subheader("Management Decisions")
    st.markdown(
        f"1. **Close the {gap_pct:.1f}% store revenue gap:** Compare **{top_store['Name']}** (₹{top_store['Value']:,}) "
        f"with **{low_store['Name']}** (₹{low_store['Value']:,}) to transfer winning practices to bottom-performing stores.\n"
        f"2. **Prioritize Electronics & top-volume SKUs:** Electronics contributes **58.7%** of total revenue "
        f"(₹146.66 Cr), while **{top_prod['Name']}** leads units sold ({top_prod['Value']:,}). Validate stock levels before reordering.\n"
        f"3. **Re-check peak hours on live data:** Because synthetic timestamps cover all 24 hours uniformly, "
        f"verify the **{peak_hr['Name']}:00** peak against actual store hours before shifting staffing."
    )
