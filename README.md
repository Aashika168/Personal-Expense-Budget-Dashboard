# Personal Expense & Budget Analytics Dashboard

A full stack personal finance web application built with **Python (Flask)**, **SQLite**, **HTML5**, and **CSS3**. Users can log daily expenses, customize monthly category budgets, track real-time spending health with threshold alerts (80% warning & 100% over-budget), and filter transaction history.

## Tech Stack
- **Frontend:** HTML5, CSS3 (Grid & Flexbox), Jinja2 Templates
- **Backend:** Python 3, Flask
- **Database:** SQLite3 (`budgets` and `expenses` relational tables)

## Key Features
- Real-time KPI summary cards (Total Budget, Total Spent, Remaining Balance)
- Full CRUD operations for expense tracking and dynamic budget limit updates
- Visual category progress bars with automatic 80% warning and over-budget badges
- Category-based SQL filtering on transaction history

## How to Run Locally
1. Clone the repository:
   `git clone https://github.com/Aashika168/Personal-Expense-Budget-Dashboard.git`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Run the server:
   `python app.py`
4. Open `http://127.0.0.1:5000` in your browser.