import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "expenses.db"

DEFAULT_BUDGETS = {
    "Food & Dining": 4000.0,
    "Transport": 1500.0,
    "Academics & Books": 2000.0,
    "Shopping": 2500.0,
    "Utilities & Bills": 2000.0,
}


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            category TEXT PRIMARY KEY,
            monthly_limit REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL
        )
    """)

    for category, limit in DEFAULT_BUDGETS.items():
        cursor.execute(
            "INSERT OR IGNORE INTO budgets (category, monthly_limit) VALUES (?, ?)",
            (category, limit),
        )

    conn.commit()
    conn.close()


@app.route("/", methods=["GET"])
def index():
    selected_category = request.args.get("category", "All")
    conn = get_db_connection()

    if selected_category != "All":
        expenses = conn.execute(
            "SELECT * FROM expenses WHERE category = ? ORDER BY expense_date DESC, id DESC",
            (selected_category,),
        ).fetchall()
    else:
        expenses = conn.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()

    budgets = conn.execute("SELECT * FROM budgets").fetchall()
    spending_rows = conn.execute(
        "SELECT category, SUM(amount) as total_spent FROM expenses GROUP BY category"
    ).fetchall()
    spent_map = {row["category"]: row["total_spent"] for row in spending_rows}

    analytics = []
    total_budget = 0.0
    total_spent = 0.0

    for b in budgets:
        cat = b["category"]
        limit = b["monthly_limit"]
        spent = spent_map.get(cat, 0.0)
        percent = min(round((spent / limit) * 100, 1), 100) if limit > 0 else 0
        raw_percent = round((spent / limit) * 100, 1) if limit > 0 else 0

        if raw_percent >= 100:
            status = "danger"
        elif raw_percent >= 80:
            status = "warning"
        else:
            status = "safe"

        analytics.append({
            "category": cat,
            "limit": limit,
            "spent": spent,
            "percent": percent,
            "raw_percent": raw_percent,
            "status": status,
        })
        total_budget += limit
        total_spent += spent

    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        analytics=analytics,
        categories=list(DEFAULT_BUDGETS.keys()),
        selected_category=selected_category,
        total_budget=total_budget,
        total_spent=total_spent,
        remaining_budget=total_budget - total_spent,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form["title"].strip()
    amount = float(request.form["amount"])
    category = request.form["category"]
    expense_date = request.form["expense_date"]

    if title and amount > 0:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO expenses (title, amount, category, expense_date) VALUES (?, ?, ?, ?)",
            (title, amount, category, expense_date),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("index"))


@app.route("/update-budget", methods=["POST"])
def update_budget():
    category = request.form["category"]
    new_limit = float(request.form["monthly_limit"])

    if new_limit >= 0:
        conn = get_db_connection()
        conn.execute(
            "UPDATE budgets SET monthly_limit = ? WHERE category = ?",
            (new_limit, category),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)