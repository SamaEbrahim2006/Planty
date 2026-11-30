
from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import date, timedelta

app = Flask(__name__)

DATABASE = "data/planty.db"

os.makedirs("data", exist_ok=True)


def get_db():
    return sqlite3.connect(DATABASE)


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            watering_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db()

    plants = conn.execute(
        "SELECT * FROM plants"
    ).fetchall()

    conn.close()

    today = date.today()

    needs_water = 0

    for plant in plants:
        if date.fromisoformat(plant[3]) <= today:
            needs_water += 1

    return render_template(
        "index.html",
        plants=plants,
        total=len(plants),
        needs_water=needs_water
    )


@app.route("/add", methods=["POST"])
def add_plant():
    name = request.form["name"]
    plant_type = request.form["type"]
    watering_date = request.form["watering_date"]

    conn = get_db()

    conn.execute(
        "INSERT INTO plants (name, type, watering_date) VALUES (?, ?, ?)",
        (name, plant_type, watering_date)
    )

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/water/<int:plant_id>")
def water_plant(plant_id):
    next_date = (date.today() + timedelta(days=3)).isoformat()

    conn = get_db()

    conn.execute(
        "UPDATE plants SET watering_date = ? WHERE id = ?",
        (next_date, plant_id)
    )

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/delete/<int:plant_id>")
def delete_plant(plant_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM plants WHERE id = ?",
        (plant_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
