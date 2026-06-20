from flask import Flask, render_template, request, redirect, flash
from models import db, Student, Grade
from tracker import StudentTracker
from sqlalchemy import func
import csv

app = Flask(__name__)
app.secret_key = "secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
tracker = StudentTracker()

with app.app_context():
    db.create_all()

# HOME
@app.route('/')
def home():
    students = Student.query.all()
    return render_template("index.html", students=students)

# ADD STUDENT
@app.route('/add_student', methods=['GET','POST'])
def add_student():
    if request.method == 'POST':
        tracker.add_student(request.form['name'], request.form['roll'])
        flash("Student Added")
        return redirect('/')
    return render_template("add_student.html")

# ADD GRADE
@app.route('/add_grade', methods=['GET','POST'])
def add_grade():
    if request.method == 'POST':
        tracker.add_grade(
            request.form['roll'],
            request.form['subject'],
            float(request.form['marks'])
        )
        flash("Grade Added")
        return redirect('/')
    return render_template("add_grade.html")

# VIEW STUDENT
@app.route('/student/<roll>')
def student(roll):
    data = tracker.get_student(roll)
    return render_template("view_student.html", data=data)

# DELETE STUDENT
@app.route('/delete_student/<int:id>')
def delete_student(id):
    student = Student.query.get(id)
    if student:
        Grade.query.filter_by(student_id=student.id).delete()
        db.session.delete(student)
        db.session.commit()
        flash("Student Deleted")
    return redirect('/')

# DELETE GRADE
@app.route('/delete_grade/<int:id>')
def delete_grade(id):
    grade = Grade.query.get(id)
    if grade:
        db.session.delete(grade)
        db.session.commit()
        flash("Grade Deleted")
    return redirect('/')

# 🏆 TOPPER
@app.route('/topper/<subject>')
def topper(subject):
    result = (
        db.session.query(Student.name, func.max(Grade.marks))
        .join(Grade, Student.id == Grade.student_id)
        .filter(Grade.subject == subject)
        .group_by(Student.id)
        .order_by(func.max(Grade.marks).desc())
        .first()
    )
    return render_template("topper.html", subject=subject, topper=result)

# 📊 CLASS AVERAGE
@app.route('/class_average/<subject>')
def class_average(subject):
    avg = db.session.query(func.avg(Grade.marks)).filter_by(subject=subject).scalar()
    return render_template("class_average.html", subject=subject, avg=avg)

# 📁 EXPORT CSV
@app.route('/export')
def export():
    students = Student.query.all()
    with open("students_backup.csv","w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name","Roll"])
        for s in students:
            writer.writerow([s.name,s.roll_number])

    return "CSV Exported Successfully"

if __name__ == "__main__":
    app.run(debug=True)