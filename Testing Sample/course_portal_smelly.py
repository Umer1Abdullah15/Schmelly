# course_portal_smelly.py
# A deliberately messy, functional Course Enrollment Portal
# with realistic, intertwined code smells.

import json
import random
import datetime

class Student:
    def __init__(self, name, roll, department, semester, gpa, balance):
        self.name = name
        self.roll = roll
        self.department = department
        self.semester = semester
        self.gpa = gpa
        self.balance = balance
        self.courses = []
        self.id_card_issued = False

class Course:
    def __init__(self, code, name, credit_hours, instructor):
        self.code = code
        self.name = name
        self.credit_hours = credit_hours
        self.instructor = instructor


class Portal:
    def __init__(self):
        self.studentList = []
        self.courses = []
        self.activity_log = []
        self.global_counter = 0
        self.config = {"max_credits": 21, "passing_gpa": 2.0}  # Magic numbers here

    # Large parameter list
    def register_student(self, name, roll, department, semester, gpa, balance, issue_card, advisor):
        s = Student(name, roll, department, semester, gpa, balance)
        s.id_card_issued = issue_card
        self.studentList.append(s)
        self.activity_log.append(f"Student {name} registered under advisor {advisor}")
        print(f"Registered {name} with roll {roll}")

    def add_course(self, code, name, credit_hours, instructor):
        c = Course(code, name, credit_hours, instructor)
        self.courses.append(c)

    # Duplicated logic but buried within other code instead of a cloned method
    def enroll_student_in_course(self, roll, course_code, term, section, allow_exceed=False):
        student = self.find_student(roll)
        if not student:
            print(f"Roll {roll} not found!")
            return
        # Some reused validation logic manually rewritten here (code duplication)
        total_credits = sum(c.credit_hours for c in self.courses if c.code in [cc.code for cc in student.courses])
        for c in self.courses:
            if c.code == course_code:
                if total_credits + c.credit_hours > self.config["max_credits"] and not allow_exceed:
                    print("Cannot enroll, credit hour limit exceeded!")
                    return
                if c.code not in [cc.code for cc in student.courses]:
                    student.courses.append(c)
                    self.activity_log.append(f"{student.name} enrolled in {c.name}")
                    print(f"{student.name} successfully enrolled in {c.name}")
                else:
                    print("Already enrolled in this course.")
                break
        else:
            print("Course not found.")

    def find_student(self, roll):
        for s in self.studentList:
            if s.roll == roll:
                return s
        return None

    def drop_course(self, roll, course_code):
        student = self.find_student(roll)
        if not student:
            print("Student not found!")
            return
        # Similar logic manually repeated (duplicate but buried)
        for c in student.courses:
            if c.code == course_code:
                student.courses.remove(c)
                self.activity_log.append(f"{student.name} dropped {c.name}")
                print(f"{student.name} dropped {c.name}")
                return
        print("Course not found in student's list!")

    def generate_fee_invoice(self, roll):
        # Long and ugly method: handles logic, calculations, printing, and I/O
        s = self.find_student(roll)
        if not s:
            print("Invalid roll for invoice.")
            return
        base_fee = 15000  # Magic number
        per_credit_fee = 4500  # Magic number
        total_credits = sum(c.credit_hours for c in s.courses)
        extra_fee = 3.14 * (s.semester % 2)  # nonsense calculation
        total_fee = base_fee + total_credits * per_credit_fee + extra_fee
        print(f"\n--- Invoice for {s.name} ---")
        print(f"Credits: {total_credits} | Base: {base_fee} | Total: {total_fee:.2f}")
        if s.balance < total_fee:
            print("Warning: Insufficient balance!")
        else:
            s.balance -= total_fee
            print("Payment successful.")
        # Logging, file writing, and random printing inside one method
        invoice = {"name": s.name, "roll": s.roll, "amount": total_fee}
        with open(f"invoice_{s.roll}.json", "w") as f:
            json.dump(invoice, f)
        print("Invoice saved.")
        self.activity_log.append(f"Generated invoice for {s.name}")
        self.global_counter += 1
        if self.global_counter % 2 == 0:
            print("Halfway milestone reached!")  # useless print
        print("-----------------------------\n")

    def summarize_department(self, dept):
        # Another semi-long, inconsistent method
        total_gpa = 0
        count = 0
        for s in self.studentList:
            if s.department == dept:
                total_gpa += s.gpa
                count += 1
        avg = total_gpa / count if count else 0
        print(f"Department: {dept} | Students: {count} | Avg GPA: {avg:.2f}")

    def dump_activity(self):
        # More god-class behaviour (I/O)
        with open("activity_log.txt", "w") as f:
            for entry in self.activity_log:
                f.write(entry + "\n")
        print("Activity log saved.")

    def auto_enroll_all(self):
        # Long method: heavy logic, loops, randomness, and no separation of concerns
        print("Auto-enrolling all students randomly...")
        for s in self.studentList:
            for c in self.courses:
                if random.choice([True, False]):
                    if len(s.courses) < 3:
                        s.courses.append(c)
                        self.activity_log.append(f"{s.name} auto-enrolled in {c.name}")
            # random weird feature envy simulation
            if s.gpa < 2.0:
                print(f"{s.name} marked as probation.")
            else:
                print(f"{s.name} in good standing.")
        print("Auto-enrollment complete.\n")


class Analytics:
    # Feature Envy: works almost entirely off Portal's internal data
    def __init__(self, portal):
        self.portal = portal

    def generate_statistics(self):
        total_courses = sum(len(s.courses) for s in self.portal.studentList)
        avg_gpa = sum(s.gpa for s in self.portal.studentList) / len(self.portal.studentList)
        richest = max(self.portal.studentList, key=lambda s: s.balance)
        print("\n==== Portal Analytics ====")
        print(f"Total Students: {len(self.portal.studentList)}")
        print(f"Total Enrollments: {total_courses}")
        print(f"Average GPA: {avg_gpa:.2f}")
        print(f"Richest Student: {richest.name} with balance {richest.balance}")
        print("===========================\n")

    def check_activity(self):
        # Another example of feature envy and pointless logic
        recent_logs = [log for log in self.portal.activity_log if "enrolled" in log]
        print("Recent enrollments:")
        for entry in recent_logs[-5:]:
            print("-", entry)


# ============================================================
# Main Execution Area
# ============================================================

if __name__ == "__main__":
    portal = Portal()

    # Register some students (large parameter list)
    portal.register_student("Ali Khan", 101, "CS", 5, 3.6, 50000, True, "Dr. Shah")
    portal.register_student("Fahad Ahmed", 102, "SE", 6, 2.9, 42000, False, "Dr. Tariq")
    portal.register_student("Atif Aslam", 103, "AI", 3, 3.8, 38000, True, "Dr. Zain")

    # Add courses
    portal.add_course("CS101", "Programming", 3, "Sir Bilal")
    portal.add_course("CS202", "Data Structures", 4, "Miss Alina")
    portal.add_course("SE301", "Software Design", 3, "Mr. Usman")

    # Do some enrollments (duplicated logic present)
    portal.enroll_student_in_course(101, "CS101", "Fall", "A")
    portal.enroll_student_in_course(101, "SE301", "Fall", "B")
    portal.enroll_student_in_course(103, "CS202", "Fall", "A", allow_exceed=True)
    portal.drop_course(101, "CS101")

    portal.generate_fee_invoice(101)
    portal.generate_fee_invoice(103)

    portal.summarize_department("CS")
    portal.auto_enroll_all()
    portal.dump_activity()

    analytics = Analytics(portal)
    analytics.generate_statistics()
    analytics.check_activity()
