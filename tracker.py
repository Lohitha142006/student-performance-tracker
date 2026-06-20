from models import db, Student, Grade

class StudentTracker:

    def add_student(self, name, roll):
        db.session.add(Student(name=name, roll_number=roll))
        db.session.commit()

    def add_grade(self, roll, subject, marks):
        student = Student.query.filter_by(roll_number=roll).first()
        if not student:
            return False

        db.session.add(Grade(student_id=student.id, subject=subject, marks=marks))
        db.session.commit()
        return True

    def get_student(self, roll):
        student = Student.query.filter_by(roll_number=roll).first()
        if not student:
            return None

        grades = Grade.query.filter_by(student_id=student.id).all()
        avg = sum([g.marks for g in grades]) / len(grades) if grades else 0

        return {
            "student": student,
            "grades": grades,
            "average": avg
        }