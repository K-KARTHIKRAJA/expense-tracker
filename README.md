# Expense Tracker with Insights

A simple web app to log daily expenses and see where your money goes, with summary cards, charts and automatic insights. Built with Python and Streamlit, using a flat UI design.

**Live demo:** [expense-tracker-7.streamlit.app](https://expense-tracker-7.streamlit.app/)

> Built as Day 2 of my **#6Days6Skills6Creations** LinkedIn challenge.

![App screenshot](screenshot.png)

## Problem

Most students don't know where their pocket money actually goes. This app makes spending visible: add an expense in a few seconds and get instant totals, trends and insights.

## Features

- **Add expenses** with date, category, amount and an optional note
- **Summary cards:** total spent, this month, average per day, top category
- **Monthly budget tracker** with a progress bar that turns orange at 80% and red when you go over
- **Auto-generated insights:** biggest category, month-over-month change, largest single expense and busiest weekday
- **Interactive charts:** spending by category, monthly trend and daily spending (Plotly)
- **Filters** by date range and category
- **Delete expenses** and **download your data as CSV**
- **Sample data button** to try the app instantly

## Tech stack

| Area | Tools |
|---|---|
| Language | Python |
| Web app | Streamlit |
| Data handling | Pandas |
| Charts | Plotly |
| Styling | Custom CSS, Lato font, Flat UI colour palette |
| Storage | CSV file |
| Deployment | Streamlit Community Cloud |

## Design

The interface follows flat design principles: minimal layout, clean sans-serif typography (Lato), bold solid colours, simple geometric icons and solid buttons with light shadows.

## Run locally

**1. Clone the repository**
```bash
git clone https://github.com/K-KARTHIKRAJA/expense-tracker.git
cd expense-tracker
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
```
On Windows, use `py -m venv venv` if `python` isn't recognised.

**3. Install the dependencies**
```bash
pip install -r requirements.txt
```

**4. Start the app**
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser and click **Load sample data** in the sidebar to explore.

## Project structure

```
expense-tracker/
├── .streamlit/
│   └── config.toml      # theme settings
├── app.py               # main Streamlit app
├── requirements.txt     # dependencies
├── .gitignore
└── README.md
```

## How it works

1. The app loads expenses from `expenses.csv` into a Pandas DataFrame, or creates an empty table if the file doesn't exist.
2. The sidebar form adds a new row and saves it back to the CSV.
3. Pandas `groupby` calculates totals by category, month and day.
4. Plotly draws the charts from those grouped results.
5. Streamlit re-runs the script on every interaction, so everything updates instantly.

## Limitations

- **Shared data on the live demo:** expenses are stored in one CSV file on the server, so all visitors see the same data. The file also resets when the app restarts or sleeps.
- **Single currency:** amounts are shown in Indian rupees (₹).
- **No user accounts:** there is no login, so the app isn't meant for private financial data.

## Future improvements

- Store each user's data separately (session state or a database such as SQLite)
- User login
- Recurring expenses and category budgets
- Export a monthly PDF report
- Multi-currency support

## What I learned

- Building and styling a data app with Streamlit
- Grouping and aggregating data with Pandas
- Turning raw numbers into readable insights
- Deploying an app from GitHub to Streamlit Community Cloud

## Author

**Karthikraja K**
[LinkedIn](https://linkedin.com/in/karthikraja-k-data-analyst) | [GitHub](https://github.com/K-KARTHIKRAJA)
