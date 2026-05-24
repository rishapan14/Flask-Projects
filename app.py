from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy.exc import OperationalError

app = Flask(__name__)

# =====================================================
# DATABASE CONFIGURATION
# =====================================================

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:root123@localhost/student_course_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# =====================================================
# STUDENT MODEL
# =====================================================

class Student(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    cgpa = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    joined_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# =====================================================
# COURSE MODEL
# =====================================================

class Course(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    course_title = db.Column(db.String(100), unique=True, nullable=False)
    course_fee = db.Column(db.Float, nullable=False)
    duration_months = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# =====================================================
# CREATE STUDENT
# =====================================================

@app.route("/api/students", methods=["POST"])
def create_student():

    try:

        data = request.get_json()

        if not data:
            return jsonify({"error": "No data provided"}), 400

        full_name = data.get("full_name")
        email = data.get("email")
        age = data.get("age")
        cgpa = data.get("cgpa", 0.0)
        joined_date = data.get("joined_date")

        # VALIDATIONS

        if not full_name:
            return jsonify({"error": "Full name is required"}), 400

        if not email:
            return jsonify({"error": "Email is required"}), 400

        existing_email = Student.query.filter_by(email=email).first()

        if existing_email:
            return jsonify({"error": "Email already exists"}), 400

        if age is None:
            return jsonify({"error": "Age is required"}), 400

        if age <= 0:
            return jsonify({"error": "Age must be positive"}), 400

        if not joined_date:
            return jsonify({"error": "Joined date is required"}), 400

        # CREATE STUDENT

        student = Student(
            full_name=full_name,
            email=email,
            age=age,
            cgpa=cgpa,
            joined_date=datetime.strptime(joined_date, "%Y-%m-%d")
        )

        db.session.add(student)
        db.session.commit()

        return jsonify({
            "message": "Student created successfully"
        }), 201

    except OperationalError:
        return jsonify({
            "error": "Database connection failed"
        }), 500

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =====================================================
# GET ALL STUDENTS
# =====================================================

@app.route("/api/students", methods=["GET"])
def get_students():

    try:

        students = Student.query.all()

        all_students = []

        for student in students:

            student_data = {
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email,
                "age": student.age,
                "cgpa": student.cgpa,
                "is_active": student.is_active,
                "joined_date": str(student.joined_date),
                "created_at": str(student.created_at)
            }

            all_students.append(student_data)

        return jsonify(all_students)

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =====================================================
# GET ONE STUDENT
# =====================================================

@app.route("/api/students/<int:id>", methods=["GET"])
def get_student(id):

    try:

        student = Student.query.get(id)

        if not student:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({
            "id": student.id,
            "full_name": student.full_name,
            "email": student.email,
            "age": student.age,
            "cgpa": student.cgpa,
            "is_active": student.is_active,
            "joined_date": str(student.joined_date),
            "created_at": str(student.created_at)
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =====================================================
# UPDATE STUDENT
# =====================================================

@app.route("/api/students/<int:id>", methods=["PUT"])
def update_student(id):

    try:

        student = Student.query.get(id)

        if not student:
            return jsonify({"error": "Student not found"}), 404

        data = request.get_json()

        if not data:
            return jsonify({"error": "No data provided"}), 400

        full_name = data.get("full_name")
        email = data.get("email")
        age = data.get("age")

        # VALIDATIONS

        if full_name == "":
            return jsonify({"error": "Full name is required"}), 400

        if age is not None and age <= 0:
            return jsonify({"error": "Age must be positive"}), 400

        # UNIQUE EMAIL CHECK

        if email:

            existing_email = Student.query.filter_by(email=email).first()

            if existing_email and existing_email.id != student.id:
                return jsonify({
                    "error": "Email already exists"
                }), 400

            student.email = email

        # UPDATE VALUES

        if full_name:
            student.full_name = full_name

        if age is not None:
            student.age = age

        db.session.commit()

        return jsonify({
            "message": "Student updated successfully"
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =====================================================
# DELETE STUDENT
# =====================================================

@app.route("/api/students/<int:id>", methods=["DELETE"])
def delete_student(id):

    try:

        student = Student.query.get(id)

        if not student:
            return jsonify({"error": "Student not found"}), 404

        db.session.delete(student)
        db.session.commit()

        return jsonify({
            "message": "Student deleted successfully"
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =====================================================
# CREATE COURSE
# =====================================================

# @app.route("/api/courses", methods=["POST"])
# def create_course():

#     try:

#         data = request.get_json()

#         if not data:
#             return jsonify({
#                 "error": "No data provided"
#             }), 400

#         course_title = data.get("course_title")
#         course_fee = data.get("course_fee")
#         duration_months = data.get("duration_months")
#         description = data.get("description")

#         # VALIDATIONS

#         if not course_title:
#             return jsonify({
#                 "error": "Course title is required"
#             }), 400

#         existing_course = Course.query.filter_by(course_title=course_title).first()

#         if existing_course:
#             return jsonify({
#                 "error": "Course title already exists"
#             }), 400

#         if course_fee is None:
#             return jsonify({
#                 "error": "Course fee is required"
#             }), 400

#         if course_fee <= 0:
#             return jsonify({
#                 "error": "Course fee must be positive"
#             }), 400

#         if duration_months is None:
#             return jsonify({
#                 "error": "Duration months is required"
#             }), 400

#         if duration_months <= 0:
#             return jsonify({
#                 "error": "Duration months must be positive"
#             }), 400

#         # CREATE COURSE

#         course = Course(
#             course_title=course_title,
#             course_fee=course_fee,
#             duration_months=duration_months,
#             description=description
#         )

#         db.session.add(course)
#         db.session.commit()

#         return jsonify({
#             "message": "Course created successfully"
#         }), 201

#     except Exception as e:
#         return jsonify({
#             "error": str(e)
#         }), 500

# # =====================================================
# # GET ALL COURSES
# # =====================================================

# @app.route("/api/courses", methods=["GET"])
# def get_courses():

#     try:

#         courses = Course.query.all()

#         all_courses = []

#         for course in courses:

#             course_data = {
#                 "id": course.id,
#                 "course_title": course.course_title,
#                 "course_fee": course.course_fee,
#                 "duration_months": course.duration_months,
#                 "description": course.description,
#                 "is_available": course.is_available,
#                 "created_at": str(course.created_at)
#             }

#             all_courses.append(course_data)

#         return jsonify(all_courses)

#     except Exception as e:
#         return jsonify({
#             "error": str(e)
#         }), 500

# # =====================================================
# # GET ONE COURSE
# # =====================================================

# @app.route("/api/courses/<int:id>", methods=["GET"])
# def get_course(id):

#     try:

#         course = Course.query.get(id)

#         if not course:
#             return jsonify({
#                 "error": "Course not found"
#             }), 404

#         return jsonify({
#             "id": course.id,
#             "course_title": course.course_title,
#             "course_fee": course.course_fee,
#             "duration_months": course.duration_months,
#             "description": course.description,
#             "is_available": course.is_available,
#             "created_at": str(course.created_at)
#         })

#     except Exception as e:
#         return jsonify({
#             "error": str(e)
#         }), 500

# # =====================================================
# # UPDATE COURSE
# # =====================================================

# @app.route("/api/courses/<int:id>", methods=["PUT"])
# def update_course(id):

#     try:

#         course = Course.query.get(id)

#         if not course:
#             return jsonify({
#                 "error": "Course not found"
#             }), 404

#         data = request.get_json()

#         if not data:
#             return jsonify({
#                 "error": "No data provided"
#             }), 400

#         course_title = data.get("course_title")
#         course_fee = data.get("course_fee")
#         duration_months = data.get("duration_months")
#         description = data.get("description")

#         # VALIDATIONS

#         if course_title == "":
#             return jsonify({
#                 "error": "Course title is required"
#             }), 400

#         if course_fee is not None and course_fee <= 0:
#             return jsonify({
#                 "error": "Course fee must be positive"
#             }), 400

#         if duration_months is not None and duration_months <= 0:
#             return jsonify({
#                 "error": "Duration months must be positive"
#             }), 400

#         # UNIQUE TITLE CHECK

#         if course_title:

#             existing_course = Course.query.filter_by(course_title=course_title).first()

#             if existing_course and existing_course.id != course.id:
#                 return jsonify({
#                     "error": "Course title already exists"
#                 }), 400

#             course.course_title = course_title

#         # UPDATE VALUES

#         if course_fee is not None:
#             course.course_fee = course_fee

#         if duration_months is not None:
#             course.duration_months = duration_months

#         if description is not None:
#             course.description = description

#         db.session.commit()

#         return jsonify({
#             "message": "Course updated successfully"
#         })

#     except Exception as e:
#         return jsonify({
#             "error": str(e)
#         }), 500

# # =====================================================
# # DELETE COURSE
# # =====================================================

# @app.route("/api/courses/<int:id>", methods=["DELETE"])
# def delete_course(id):

#     try:

#         course = Course.query.get(id)

#         if not course:
#             return jsonify({
#                 "error": "Course not found"
#             }), 404

#         db.session.delete(course)
#         db.session.commit()

#         return jsonify({
#             "message": "Course deleted successfully"
#         })

#     except Exception as e:
#         return jsonify({
#             "error": str(e)
#         }), 500


@app.route("/")
def home():
    return "Flask CRUD API Running Successfully"

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)