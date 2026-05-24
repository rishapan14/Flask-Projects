from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:root123@localhost/student_course_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    joined_date = db.Column(db.String(100), nullable=False)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_title = db.Column(db.String(100), unique=True, nullable=False)
    course_fee = db.Column(db.Float, nullable=False)
    duration_months = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)



@app.route('/api/students', methods=['POST'])
def create_student():

    data = request.json

    student = Student(
        full_name=data['full_name'],
        email=data['email'],
        age=data['age'],
        joined_date=data['joined_date']
    )

    db.session.add(student)
    db.session.commit()

    return jsonify({"message": "Student created"})

@app.route('/api/students', methods=['GET'])
def get_students():

    students = Student.query.all()

    output = []

    for student in students:
        output.append({
            "id": student.id,
            "full_name": student.full_name,
            "email": student.email,
            "age": student.age
        })

    return jsonify(output)

@app.route('/api/students/<int:id>', methods=['GET'])
def get_student(id):

    student = Student.query.get(id)

    if not student:
        return jsonify({"error": "Student not found"})

    return jsonify({
        "id": student.id,
        "full_name": student.full_name
    })

@app.route('/api/students/<int:id>', methods=['PUT'])
def update_student(id):

    student = Student.query.get(id)

    if not student:
        return jsonify({"error": "Student not found"})

    data = request.json

    student.full_name = data['full_name']

    db.session.commit()

    return jsonify({"message": "Student updated"})



@app.route("/")
def home():
    return "Flask Running"

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)