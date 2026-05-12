# university_portal_smelly.py
# =============================================================
# A bigger, more realistic smelly code example for Software Re-engineering
# =============================================================

import json
import random
import datetime

class Student:
    def __init__(self, name, roll, dept, semester, gpa, balance):
        self.name = name
        self.roll = roll
        self.dept = dept
        self.semester = semester
        self.gpa = gpa
        self.balance = balance
        self.courses = []
        self.attendance = {}
        self.warning_count = 0
        self.passed = False


class Course:
    def __init__(self, code, name, credit_hours, instructor, room_no):
        self.code = code
        self.name = name
        self.credit_hours = credit_hours
        self.instructor = instructor
        self.room_no = room_no  # Magic number appears here later


class UniversityPortal:
    def __init__(self):
        self.students = []
        self.courses = []
        self.activity = []
        self.total_fees_collected = 0
        self.credit_limit = 21
        self.min_attendance = 75  # Magic number
        self.report_generated = False

    # Large parameter list
    def register_student(self, name, roll, dept, semester, gpa, balance, id_card, blood_group):
        s = Student(name, roll, dept, semester, gpa, balance)
        s.blood_group = blood_group
        s.id_card = id_card
        self.students.append(s)
        print(f"Student {name} registered successfully.")

    def add_course(self, code, name, credit_hours, instructor, room_no):
        c = Course(code, name, credit_hours, instructor, room_no)
        self.courses.append(c)

    def find_student(self, roll):
        for s in self.students:
            if s.roll == roll:
                return s
        return None

    # Subtle duplication: slightly different logic copied over
    def enroll_student(self, roll, course_code, allow_extra=False):
        s = self.find_student(roll)
        if not s:
            print(f"Roll {roll} not found!")
            return
        for c in self.courses:
            if c.code == course_code:
                total_credits = sum(cc.credit_hours for cc in s.courses)
                if total_credits + c.credit_hours > self.credit_limit and not allow_extra:
                    print("Credit limit exceeded! Enrollment denied.")
                    return
                s.courses.append(c)
                s.attendance[c.code] = random.randint(60, 100)
                self.activity.append(f"{s.name} enrolled in {c.name}")
                print(f"{s.name} successfully enrolled in {c.name}")
                return
        print("Course not found.")

    def drop_course(self, roll, course_code):
        s = self.find_student(roll)
        if not s:
            print("Student not found for drop.")
            return
        # Rewritten logic similar to enroll_student — a real-world duplication smell
        found = False
        for c in s.courses:
            if c.code == course_code:
                s.courses.remove(c)
                self.activity.append(f"{s.name} dropped {c.name}")
                print(f"{s.name} dropped {c.name}")
                found = True
                break
        if not found:
            print("Course not found in record.")

    def record_attendance(self, roll, course_code, attendance_percent):
        s = self.find_student(roll)
        if not s:
            print("Student not found for attendance.")
            return
        # Magic numbers and conditions
        if attendance_percent < 0 or attendance_percent > 100:
            print("Invalid attendance value.")
            return
        s.attendance[course_code] = attendance_percent
        if attendance_percent < self.min_attendance:
            s.warning_count += 1
            print(f"{s.name} attendance warning ({s.warning_count})")
        else:
            print(f"{s.name}'s attendance recorded at {attendance_percent}%")

    def calculate_fees(self, roll):
        # Long method — calculates, validates, prints, and logs
        s = self.find_student(roll)
        if not s:
            print("Invalid roll number.")
            return
        per_credit_fee = 4000  # Magic number
        base_fee = 12000       # Magic number
        total_credits = sum(c.credit_hours for c in s.courses)
        total_fee = base_fee + per_credit_fee * total_credits
        if s.gpa > 3.5:
            total_fee *= 0.9
        elif s.gpa > 3.0:
            total_fee *= 0.95
        elif s.gpa < 2.0:
            total_fee *= 1.2
        if s.balance >= total_fee:
            s.balance -= total_fee
            self.total_fees_collected += total_fee
            print(f"{s.name} fee paid successfully! Remaining: {s.balance}")
        else:
            print(f"{s.name} does not have enough balance!")
        self.activity.append(f"Fee processed for {s.name}")
        # Writing to file inline
        with open(f"fee_{s.roll}.json", "w") as f:
            json.dump({"roll": s.roll, "total_fee": total_fee}, f)
        print(f"Fee receipt generated for {s.name}.\n")

    def mark_results(self):
        # Long mixed method — processes grades and prints reports
        for s in self.students:
            passed_courses = 0
            failed_courses = 0
            for c in s.courses:
                score = random.randint(40, 100)  # Magic numbers
                if score < 50:
                    failed_courses += 1
                else:
                    passed_courses += 1
            if failed_courses > 2 or s.gpa < 2.0:
                s.passed = False
            else:
                s.passed = True
            print(f"{s.name} - Passed: {s.passed} ({passed_courses} passed, {failed_courses} failed)")
            self.activity.append(f"Results processed for {s.name}")

    def department_summary(self, dept):
        count = 0
        total_gpa = 0
        for s in self.students:
            if s.dept == dept:
                total_gpa += s.gpa
                count += 1
        if count > 0:
            avg_gpa = total_gpa / count
        else:
            avg_gpa = 0
        print(f"Dept: {dept}, Students: {count}, Avg GPA: {avg_gpa:.2f}")

    def save_summary(self):
        # God class: directly writing summary files
        with open("portal_summary.txt", "w") as f:
            f.write(f"Total Students: {len(self.students)}\n")
            f.write(f"Total Fees Collected: {self.total_fees_collected}\n")
            f.write("Activity Logs:\n")
            for a in self.activity[-10:]:
                f.write(a + "\n")
        print("Summary saved to portal_summary.txt")

    def overworked_function(self):
        # The “epic” long method — too many roles in one
        print("\nPerforming full semester audit...")
        total_credit_hours = 0
        high_achievers = []
        for s in self.students:
            total_credit_hours += sum(c.credit_hours for c in s.courses)
            if s.gpa > 3.8 and s.warning_count == 0:
                high_achievers.append(s.name)
            if len(s.courses) == 0:
                print(f"{s.name} not enrolled in any course!")
            elif s.balance < 10000:
                print(f"{s.name} might face financial hold.")
        print(f"Total Credit Hours across students: {total_credit_hours}")
        print("High Achievers:", high_achievers)
        print("Audit Completed.\n")
        self.report_generated = True


class Statistics:
    # Feature Envy: Uses UniversityPortal data directly
    def __init__(self, portal):
        self.portal = portal

    def generate_statistics(self):
        avg_balance = sum(s.balance for s in self.portal.students) / len(self.portal.students)
        richest = max(self.portal.students, key=lambda s: s.balance)
        print("\n===== Portal Stats =====")
        print(f"Students: {len(self.portal.students)}")
        print(f"Average Balance: {avg_balance:.2f}")
        print(f"Richest Student: {richest.name} ({richest.balance})")
        print("========================\n")

    def risky_students(self):
        # Another example of feature envy
        print("Students on academic probation:")
        for s in self.portal.students:
            if s.gpa < 2.0 or s.warning_count > 2:
                print(f"- {s.name} ({s.gpa} GPA, warnings: {s.warning_count})")


# =============================================================
# Main Section
# =============================================================
if __name__ == "__main__":
    uni = UniversityPortal()

    # Register Students
    uni.register_student("Ali Khan", 101, "CS", 5, 3.6, 50000, True, "B+")
    uni.register_student("Atif Aslam", 102, "AI", 4, 2.5, 45000, False, "O+")
    uni.register_student("Shoaib Malik", 103, "SE", 7, 3.9, 60000, True, "A+")

    # Add Courses
    uni.add_course("CS101", "Programming", 3, "Mr. Bilal", 201)
    uni.add_course("SE201", "UML Design", 4, "Ms. Fatima", 105)
    uni.add_course("AI401", "Neural Networks", 3, "Dr. Zain", 307)

    # Enroll Students
    uni.enroll_student(101, "CS101")
    uni.enroll_student(101, "SE201")
    uni.enroll_student(102, "AI401")
    uni.drop_course(101, "AI401")  # Intentional no-op

    # Attendance and Fees
    uni.record_attendance(101, "CS101", 65)
    uni.record_attendance(102, "AI401", 90)
    uni.record_attendance(103, "SE201", 50)

    uni.calculate_fees(101)
    uni.calculate_fees(103)

    # Results, summary, and audit
    uni.mark_results()
    uni.department_summary("CS")
    uni.overworked_function()
    uni.save_summary()

    # Statistics
    stats = Statistics(uni)
    stats.generate_statistics()
    stats.risky_students()
