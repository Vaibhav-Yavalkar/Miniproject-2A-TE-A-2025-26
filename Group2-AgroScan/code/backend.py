from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__, template_folder=os.path.dirname(__file__))
CORS(app)

def init_db():
    db_path = os.path.join(os.path.dirname(__file__), "feedback.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            subject TEXT,
            message TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def contact():
    with open(os.path.join(os.path.dirname(__file__), 'contact.html'), 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/save_feedback", methods=["POST"])
def save_feedback():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    subject = data.get("subject")
    message = data.get("message")
    db_path = os.path.join(os.path.dirname(__file__), "feedback.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO feedback (name, email, subject, message) VALUES (?, ?, ?, ?)",
                   (name, email, subject, message))
    conn.commit()
    conn.close()
    return jsonify({"message": "Feedback saved successfully"}), 200


# ✅ Show feedback directly using render_template_string
@app.route("/view_feedback")
def view_feedback():
    db_path = os.path.join(os.path.dirname(__file__), "feedback.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name, email, subject, message FROM feedback")
    data = cursor.fetchall()
    conn.close()

    # Load the HTML from file manually and render it as a Jinja template
    html_path = os.path.join(os.path.dirname(__file__), "view_feedback.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return render_template_string(html_content, feedbacks=data)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
