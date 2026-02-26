from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

# DB init
def init_db():
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  text TEXT,
                  completed INTEGER,
                  priority TEXT,
                  time TEXT,
                  category TEXT)""")
    conn.commit()
    conn.close()

init_db()

# AI suggestion
def suggest_task_details(text):
    text = text.lower()
    if "interview" in text:
        return "High", "2h", "Career"
    elif "buy" in text:
        return "Low", "30m", "Personal"
    return "Medium", "1h", "General"

# Add task
@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.json
    text = data["text"]

    priority, time, category = suggest_task_details(text)

    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("INSERT INTO tasks (text, completed, priority, time, category) VALUES (?,0,?,?,?)",
              (text, priority, time, category))
    conn.commit()
    conn.close()

    return jsonify({"message": "Task added"})

# Get tasks
@app.route("/tasks", methods=["GET"])
def get_tasks():
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    tasks = c.execute("SELECT * FROM tasks").fetchall()
    conn.close()

    result = []
    for t in tasks:
        result.append({
            "id": t[0],
            "text": t[1],
            "completed": t[2],
            "priority": t[3],
            "time": t[4],
            "category": t[5]
        })
    return jsonify(result)

# Complete
@app.route("/tasks/<int:id>", methods=["PUT"])
def complete_task(id):
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("UPDATE tasks SET completed=1 WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Completed"})

# Delete
@app.route("/tasks/<int:id>", methods=["DELETE"])
def delete_task(id):
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"})

if __name__ == "__main__":
    app.run(debug=True)