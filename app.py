from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os

app = Flask(__name__)

# 🔌 CONFIG DATABASE
if os.getenv("CI") == "true":
    # gunakan SQLite saat CI
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Janpau*2808@db.wgmaqfwaumkladsbvslp.supabase.co:5432/postgres?sslmode=require'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# INIT DB
db = SQLAlchemy(app)

# 🧱 MODEL
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.Text)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description
        }

# 🏠 ROOT
@app.route('/')
def home():
    return "EduCare API Running"

# ❤️ HEALTH CHECK
@app.route('/health')
def health():
    return jsonify({"status": "OK"})

# 🧪 TEST DATABASE
@app.route('/db-test')
def db_test():
    try:
        db.session.execute(text('SELECT 1'))
        return {"message": "Database connected!"}
    except Exception as e:
        return {"message": "Database failed!", "error": str(e)}

# 🟢 CREATE TASK
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()

    new_task = Task(
        title=data['title'],
        description=data['description']
    )

    db.session.add(new_task)
    db.session.commit()

    return jsonify(new_task.to_dict()), 201

# 🔵 READ ALL TASKS
@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([task.to_dict() for task in tasks])

# 🟡 UPDATE TASK
@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    task = Task.query.get(id)

    if not task:
        return {"message": "Task not found"}, 404

    data = request.get_json()

    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)

    db.session.commit()

    return jsonify(task.to_dict())

# 🔴 DELETE TASK
@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    task = Task.query.get(id)

    if not task:
        return {"message": "Task not found"}, 404

    db.session.delete(task)
    db.session.commit()

    return {"message": "Task deleted"}

# ▶️ RUN APP + CREATE TABLE (hanya saat run langsung)
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)