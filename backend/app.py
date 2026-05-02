from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

# App create
app = Flask(__name__)
CORS(app)

# DB config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(10))


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    created_by = db.Column(db.Integer)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.String(200))
    status = db.Column(db.String(20))
    assigned_to = db.Column(db.Integer)
    project_id = db.Column(db.Integer)
    deadline = db.Column(db.String(20))


# Create DB
with app.app_context():
    db.create_all()

# ---------------- ROUTES ---------------- #

@app.route('/')
def home():
    return "Server Running"


@app.route('/register', methods=['POST'])
def register():
    data = request.json

    new_user = User(
        name=data['name'],
        email=data['email'],
        password=data['password'],
        role=data['role']
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"})


@app.route('/login', methods=['POST'])
def login():
    data = request.json

    user = User.query.filter_by(
        email=data['email'],
        password=data['password']
    ).first()

    if user:
        return jsonify({
            "message": "Login successful",
            "user_id": user.id,
            "role": user.role
        })
    else:
        return jsonify({"message": "Invalid credentials"}), 401


@app.route('/create-task', methods=['POST'])
def create_task():
    data = request.json

    user_id = int(data.get('user_id'))  # 👈 convert here
    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "Invalid user"}), 400

    if user.role != "Admin":
        return jsonify({"message": "Only Admin can create tasks"}), 403

    task = Task(
        title=data['title'],
        description=data['description'],
        status="Pending",
        assigned_to=data['assigned_to'],
        project_id=data['project_id'],
        deadline=data['deadline']
    )

    db.session.add(task)
    db.session.commit()

    return jsonify({"message": "Task created"})


@app.route('/update-task/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.json

    task = Task.query.get(task_id)

    if not task:
        return jsonify({"message": "Task not found"}), 404

    task.status = data['status']
    db.session.commit()

    return jsonify({"message": "Task updated"})


@app.route('/tasks/<int:user_id>', methods=['GET'])
def get_tasks(user_id):
    tasks = Task.query.filter_by(assigned_to=user_id).all()

    task_list = []

    for t in tasks:
        task_list.append({
            "id": t.id,
            "title": t.title,
            "status": t.status,
            "deadline": t.deadline
        })

    return jsonify(task_list)


# Run server
if __name__ == '__main__':
    app.run(debug=True)