import os
import random
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------
# Settings
# ---------------------------------------------------------------
st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")

CSV_FILE = "expenses.csv"
COLUMNS = ["Date", "Category", "Amount", "Note"]
CATEGORIES = ["Food", "Transport", "Shopping", "Entertainment",
              "Bills", "Education", "Health", "Other"]
CURRENCY = "₹"

# Flat UI colour palette
TURQUOISE = "#1abc9c"
BLUE = "#3498db"
PURPLE = "#9b59b6"
RED = "#e74c3c"
ORANGE = "#f39c12"
GREEN = "#2ecc71"
CARROT = "#e67e22"
NAVY = "#2c3e50"
LIGHT = "#ecf0f1"
FLAT_COLORS = [BLUE, TURQUOISE, ORANGE, RED, PURPLE, GREEN, CARROT, NAVY]

# ---------------------------------------------------------------
# Flat UI styling (Lato font, solid colours, square-ish shapes)
# ---------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap');

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3,
.stApp button, .stApp input, .stApp textarea,
.stApp [data-testid="stMarkdownContainer"] {
    font-family: 'Lato', sans-serif;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1200px; }

/* Hero banner */
.hero { background: #2c3e50; color: #fff; padding: 26px 30px; border-radius: 6px;
        border-bottom: 5px solid #1abc9c; margin-bottom: 8px; }
.hero-title { font-size: 2rem; font-weight: 900; line-height: 1.2; }
.hero-sub { font-size: 1rem; opacity: .85; margin-top: 4px; }

/* Section titles */
.section-title { font-size: 1.25rem; font-weight: 900; color: #2c3e50;
                 margin: 30px 0 14px; padding-left: 12px; border-left: 5px solid #3498db; }
.side-title { font-size: 1rem; font-weight: 900; color: #2c3e50;
              text-transform: uppercase; letter-spacing: .06em; margin: 6px 0 10px; }

/* Summary cards */
.flat-card { display: flex; align-items: center; gap: 14px; padding: 18px 20px;
             border-radius: 6px; color: #fff; box-shadow: 0 2px 0 rgba(0,0,0,.12); }
.flat-card-label { font-size: .75rem; font-weight: 700; text-transform: uppercase;
                   letter-spacing: .08em; opacity: .9; }
.flat-card-value { font-size: 1.7rem; font-weight: 900; line-height: 1.2; }
.flat-card-sub { font-size: .8rem; opacity: .9; }

/* Insights and alerts */
.insight { background: #ecf0f1; border-left: 4px solid #3498db; border-radius: 4px;
           padding: 10px 14px; margin-bottom: 8px; color: #2c3e50; }
.flat-alert { padding: 10px 14px; border-radius: 4px; color: #fff; font-weight: 700;
              margin-top: 8px; }

/* Budget bar */
.bar-label { font-weight: 700; color: #2c3e50; margin-bottom: 6px; }
.bar-wrap { background: #ecf0f1; border-radius: 4px; height: 16px; overflow: hidden; }
.bar-fill { height: 16px; border-radius: 4px; }

/* Flat buttons: solid colour, light shadow, slightly rounded corners */
.stButton > button, .stFormSubmitButton > button,
[data-testid="stDownloadButton"] button {
    background: #3498db; color: #fff; border: none; border-radius: 4px;
    font-weight: 700; padding: .5rem 1.1rem; box-shadow: 0 2px 0 #2980b9;
}
.stButton > button:hover, .stFormSubmitButton > button:hover,
[data-testid="stDownloadButton"] button:hover {
    background: #2980b9; color: #fff; border: none;
}
.stButton > button:disabled { background: #bdc3c7; box-shadow: 0 2px 0 #95a5a6; color: #fff; }
</style>
""",
    unsafe_allow_html=True,
)

# Simple geometric icons (flat, single colour)
ICONS = {
    "wallet": '<svg viewBox="0 0 24 24" width="30" height="30" fill="#fff"><path d="M3 6a2 2 0 0 1 2-2h13v3H5v1h15a1 1 0 0 1 1 1v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><circle cx="17" cy="14.5" r="1.6" fill="rgba(0,0,0,.3)"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" width="30" height="30"><rect x="3" y="5" width="18" height="16" rx="2" fill="none" stroke="#fff" stroke-width="2"/><rect x="3" y="5" width="18" height="5" fill="#fff"/></svg>',
    "bars": '<svg viewBox="0 0 24 24" width="30" height="30" fill="#fff"><rect x="4" y="12" width="4" height="8"/><rect x="10" y="8" width="4" height="12"/><rect x="16" y="4" width="4" height="16"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" width="30" height="30" fill="#fff"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.8" fill="rgba(0,0,0,.3)"/></svg>',
}


def card(label: str, value: str, sub: str, color: str, icon: str) -> str:
    """HTML for one flat summary card (kept on one line for Markdown)."""
    return (f'<div class="flat-card" style="background:{color}">'
            f'<div>{ICONS[icon]}</div>'
            f'<div><div class="flat-card-label">{label}</div>'
            f'<div class="flat-card-value">{value}</div>'
            f'<div class="flat-card-sub">{sub}</div></div></div>')


def section(title: str) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def style_fig(fig, height: int = 360):
    """Apply a clean, flat look to a Plotly chart."""
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Lato, sans-serif", color=NAVY, size=13),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=50, b=10),
        title=dict(font=dict(size=18)), height=height,
    )
    return fig


# ---------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------
def load_data() -> pd.DataFrame:
    """Load expenses from the CSV file (or return an empty table)."""
    if not os.path.exists(CSV_FILE):
        return pd.DataFrame(columns=COLUMNS).astype(
            {"Date": "datetime64[ns]", "Amount": "float"}
        )
    df = pd.read_csv(CSV_FILE)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Note"] = df["Note"].fillna("")
    df = df.dropna(subset=["Date", "Amount"]).reset_index(drop=True)
    return df


def save_data(df: pd.DataFrame) -> None:
    """Save expenses to CSV with dates stored as plain YYYY-MM-DD text."""
    out = df.copy()
    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")
    out.to_csv(CSV_FILE, index=False)


def make_sample_data(n: int = 60) -> pd.DataFrame:
    """Generate realistic fake expenses for the last 90 days (for demos)."""
    random.seed(42)
    ranges = {
        "Food": (60, 450), "Transport": (30, 300), "Shopping": (300, 2500),
        "Entertainment": (100, 800), "Bills": (200, 1500),
        "Education": (150, 1200), "Health": (100, 900), "Other": (50, 500),
    }
    weights = [30, 20, 10, 10, 8, 8, 6, 8]
    rows = []
    for _ in range(n):
        cat = random.choices(CATEGORIES, weights=weights)[0]
        low, high = ranges[cat]
        rows.append({
            "Date": pd.Timestamp(date.today() - timedelta(days=random.randint(0, 89))),
            "Category": cat,
            "Amount": round(random.uniform(low, high), 0),
            "Note": "Sample entry",
        })
    return pd.DataFrame(rows)


def month_total(df: pd.DataFrame, month: pd.Period) -> float:
    """Total spending in a given month."""
    if df.empty:
        return 0.0
    mask = df["Date"].dt.to_period("M") == month
    return float(df.loc[mask, "Amount"].sum())


# ---------------------------------------------------------------
# Load data and header
# ---------------------------------------------------------------
df = load_data()

st.markdown(
    '<div class="hero"><div class="hero-title">Expense Tracker</div>'
    '<div class="hero-sub">Log your spending and see where your money goes.</div></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Sidebar: add expense, budget, data tools
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="side-title">Add expense</div>', unsafe_allow_html=True)
    with st.form("add_expense_form", clear_on_submit=True):
        exp_date = st.date_input("Date", value=date.today())
        exp_cat = st.selectbox("Category", CATEGORIES)
        exp_amount = st.number_input(f"Amount ({CURRENCY})", min_value=0.0,
                                     step=10.0, format="%.2f")
        exp_note = st.text_input("Note (optional)")
        submitted = st.form_submit_button("Add expense")

    if submitted:
        if exp_amount <= 0:
            st.warning("Please enter an amount greater than 0.")
        else:
            new_row = pd.DataFrame([{
                "Date": pd.to_datetime(exp_date),
                "Category": exp_cat,
                "Amount": float(exp_amount),
                "Note": exp_note.strip(),
            }])
            df = pd.concat([df, new_row], ignore_index=True)
            save_data(df)
            st.success("Expense added!")
            st.rerun()

    st.divider()
    st.markdown('<div class="side-title">Monthly budget</div>', unsafe_allow_html=True)
    budget = st.number_input(f"Budget ({CURRENCY})", min_value=0.0,
                             value=10000.0, step=500.0)

    st.divider()
    st.markdown('<div class="side-title">Data tools</div>', unsafe_allow_html=True)
    if st.button("Load sample data"):
        df = make_sample_data()
        save_data(df)
        st.rerun()

    confirm_clear = st.checkbox("I want to delete all data")
    if st.button("Clear all data", disabled=not confirm_clear):
        df = pd.DataFrame(columns=COLUMNS)
        save_data(df)
        st.rerun()

# ---------------------------------------------------------------
# Empty state
# ---------------------------------------------------------------
if df.empty:
    st.info("No expenses yet. Add one from the sidebar, "
            "or click **Load sample data** to try the app.")
    st.stop()

# ---------------------------------------------------------------
# Filters
# ---------------------------------------------------------------
section("Filters")
f1, f2 = st.columns(2)

min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
with f1:
    date_range = st.date_input("Date range", value=(min_d, max_d),
                               min_value=min_d, max_value=max(max_d, date.today()))
with f2:
    chosen_cats = st.multiselect("Categories", CATEGORIES, default=CATEGORIES)

# date_input returns 1 value while the user is still picking a range
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start, end = date_range
else:
    start, end = min_d, max_d

mask = (
    (df["Date"].dt.date >= start)
    & (df["Date"].dt.date <= end)
    & (df["Category"].isin(chosen_cats))
)
view = df[mask].copy()

if view.empty:
    st.warning("No expenses match the selected filters.")
    st.stop()

# ---------------------------------------------------------------
# Summary cards
# ---------------------------------------------------------------
current_month = pd.Period(date.today(), freq="M")
last_month = current_month - 1

total_spent = view["Amount"].sum()
this_month_spent = month_total(df, current_month)
last_month_spent = month_total(df, last_month)
num_days = (view["Date"].max() - view["Date"].min()).days + 1
avg_per_day = total_spent / num_days
by_category = view.groupby("Category")["Amount"].sum().sort_values(ascending=False)
top_category = by_category.index[0]
top_share = by_category.iloc[0] / total_spent

section("Summary")
c1, c2, c3, c4 = st.columns(4)
c1.markdown(card("Total spent", f"{CURRENCY}{total_spent:,.0f}",
                 f"{len(view)} expenses", BLUE, "wallet"), unsafe_allow_html=True)
c2.markdown(card("This month", f"{CURRENCY}{this_month_spent:,.0f}",
                 f"Last month {CURRENCY}{last_month_spent:,.0f}", TURQUOISE, "calendar"),
            unsafe_allow_html=True)
c3.markdown(card("Average per day", f"{CURRENCY}{avg_per_day:,.0f}",
                 f"Over {num_days} days", ORANGE, "bars"), unsafe_allow_html=True)
c4.markdown(card("Top category", top_category,
                 f"{top_share:.0%} of spending", PURPLE, "tag"), unsafe_allow_html=True)

# ---------------------------------------------------------------
# Budget progress
# ---------------------------------------------------------------
if budget > 0:
    used = this_month_spent / budget
    bar_color = GREEN if used < 0.8 else (ORANGE if used <= 1 else RED)
    section("Monthly budget")
    st.markdown(
        f'<div class="bar-label">{used:.0%} used '
        f'({CURRENCY}{this_month_spent:,.0f} of {CURRENCY}{budget:,.0f})</div>'
        f'<div class="bar-wrap"><div class="bar-fill" '
        f'style="width:{min(used, 1.0) * 100:.0f}%;background:{bar_color}"></div></div>',
        unsafe_allow_html=True,
    )
    if used > 1:
        st.markdown(f'<div class="flat-alert" style="background:{RED}">'
                    f'You are over budget by {CURRENCY}{this_month_spent - budget:,.0f}.</div>',
                    unsafe_allow_html=True)
    elif used >= 0.8:
        st.markdown(f'<div class="flat-alert" style="background:{ORANGE}">'
                    f'You have used more than 80% of this month\'s budget.</div>',
                    unsafe_allow_html=True)

# ---------------------------------------------------------------
# Insights
# ---------------------------------------------------------------
section("Insights")
insights = [f"<b>{top_category}</b> is your biggest expense, "
            f"at {top_share:.0%} of the spending shown."]

if last_month_spent > 0:
    change = (this_month_spent - last_month_spent) / last_month_spent
    direction = "up" if change > 0 else "down"
    insights.append(f"This month's spending is <b>{direction} {abs(change):.0%}</b> "
                    f"compared to last month.")

biggest = view.loc[view["Amount"].idxmax()]
insights.append(f"Your single biggest expense was <b>{CURRENCY}{biggest['Amount']:,.0f}</b> "
                f"on {biggest['Category']} ({biggest['Date']:%d %b %Y}).")

weekday_totals = view.groupby(view["Date"].dt.day_name())["Amount"].sum()
insights.append(f"You spend the most on <b>{weekday_totals.idxmax()}s</b>.")

accent_cycle = [BLUE, TURQUOISE, ORANGE, PURPLE]
for i, text in enumerate(insights):
    st.markdown(f'<div class="insight" style="border-left-color:{accent_cycle[i % 4]}">'
                f'{text}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Charts
# ---------------------------------------------------------------
section("Charts")
left, right = st.columns(2)

with left:
    cat_df = by_category.reset_index()
    fig_cat = px.pie(cat_df, names="Category", values="Amount", hole=0.5,
                     title="Spending by category", color_discrete_sequence=FLAT_COLORS)
    fig_cat.update_traces(textinfo="percent",
                          marker=dict(line=dict(color="#ffffff", width=2)))
    st.plotly_chart(style_fig(fig_cat), theme=None)

with right:
    monthly = (view.assign(Month=view["Date"].dt.to_period("M").astype(str))
                   .groupby("Month", as_index=False)["Amount"].sum())
    fig_month = px.bar(monthly, x="Month", y="Amount", title="Monthly spending trend")
    fig_month.update_traces(marker_color=BLUE)
    fig_month.update_layout(yaxis_title=f"Amount ({CURRENCY})", xaxis_title=None)
    st.plotly_chart(style_fig(fig_month), theme=None)

daily = view.groupby(view["Date"].dt.date, as_index=False)["Amount"].sum()
daily.columns = ["Date", "Amount"]
fig_daily = px.line(daily, x="Date", y="Amount", markers=True, title="Daily spending")
fig_daily.update_traces(line=dict(color=TURQUOISE, width=3), marker=dict(size=7))
fig_daily.update_layout(yaxis_title=f"Amount ({CURRENCY})", xaxis_title=None)
st.plotly_chart(style_fig(fig_daily, height=320), theme=None)

# ---------------------------------------------------------------
# Table, download, delete
# ---------------------------------------------------------------
section("All expenses")
table = view.sort_values("Date", ascending=False).copy()
table["Date"] = table["Date"].dt.strftime("%d %b %Y")
st.dataframe(table)

st.download_button("Download as CSV",
                   data=view.assign(Date=view["Date"].dt.strftime("%Y-%m-%d"))
                            .to_csv(index=False),
                   file_name="expenses_export.csv", mime="text/csv")

with st.expander("Delete an expense"):
    options = list(table.index)
    to_delete = st.selectbox(
        "Choose an expense",
        options,
        format_func=lambda i: (f"{df.loc[i, 'Date']:%d %b %Y} | {df.loc[i, 'Category']} | "
                               f"{CURRENCY}{df.loc[i, 'Amount']:,.0f} | {df.loc[i, 'Note']}"),
    )
    if st.button("Delete selected expense"):
        df = df.drop(index=to_delete).reset_index(drop=True)
        save_data(df)
        st.rerun()