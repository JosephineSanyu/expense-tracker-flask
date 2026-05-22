from flask import Flask, render_template, request, redirect
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path("expenses.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL
            )
            """
        )


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        category = request.form["category"]
        amount = float(request.form["amount"])
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO expenses (name, category, amount) VALUES (?, ?, ?)",
                (name, category, amount),
            )
        return redirect("/")

    with get_connection() as conn:
        expenses = conn.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
        total = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
    return render_template("index.html", expenses=expenses, total=total)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
