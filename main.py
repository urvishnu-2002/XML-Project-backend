from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'ReviewsDB.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS Reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            review TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5)
        )
    ''')
    conn.commit()
    conn.close()

app = Flask(__name__)

@app.route('/')
def index():
    success = request.args.get('success')
    return render_template('index.html', success=success)

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    review = request.form.get('review', '').strip()
    rating = request.form.get('rating')

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        return "Invalid rating", 400

    if not (name and email and phone and review and 1 <= rating <= 5):
        return "Missing or invalid fields", 400

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO Reviews (name, email, phone, review, rating) VALUES (?, ?, ?, ?, ?)',
        (name, email, phone, review, rating)
    )
    conn.commit()
    conn.close()

    return redirect(url_for('index', success=1))

@app.route('/reviews')
def reviews():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM Reviews ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    # convert rows to list of dicts for JSON
    data = [dict(r) for r in rows]
    return jsonify(reviews=data)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)