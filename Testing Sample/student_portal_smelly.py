# student_portal_smelly.py
# ============================================================
# A deliberately horrible, yet functioning Student Management System
# that violates every software design principle possible.
# ============================================================

import json
import random
import time

class Student:
    def __init__(self, name, roll, dept, semester, gpa, age, fee, hostel):
        # Magic numbers incoming
        self.name = name
        self.roll = roll
        self.dept = dept
        self.semester = semester
        self.gpa = gpa
        self.age = age
        self.fee = fee
        self.hostel = hostel
        self.performance_score = 0
        self.enrolled = True
        self.subjects = ["AI", "ML", "OOP", "DB", "SE"]
        self.random_field1 = 42   # Magic number
        self.random_field2 = 99.9 # Another magic number

class StudentManager:
    def __init__(self):
        self.students = []
        self.records_loaded = False

    # Large parameter list
    def add_student(self, name, roll, dept, semester, gpa, age, fee, hostel):
        s = Student(name, roll, dept, semester, gpa, age, fee, hostel)
        self.students.append(s)
        print(f"Added student: {name}")

    def remove_student(self, roll):
        for s in self.students:
            if s.roll == roll:
                self.students.remove(s)
                print(f"Removed student with roll {roll}")
                return
        print("Student not found.")

    def calculate_discount(self, gpa, fee):
        # Duplicated logic block #1
        if gpa > 3.8:
            return fee * 0.85
        elif gpa > 3.4:
            return fee * 0.9
        elif gpa > 3.0:
            return fee * 0.95
        else:
            return fee

    def calculate_hostel_discount(self, gpa, fee):
        # Duplicated logic block #2
        if gpa > 3.8:
            return fee * 0.85
        elif gpa > 3.4:
            return fee * 0.9
        elif gpa > 3.0:
            return fee * 0.95
        else:
            return fee

    def update_student_fee(self):
        # Long and useless function: prints, sleeps, processes all students
        print("Starting Fee Update (prepare for chaos)...")
        time.sleep(0.2)
        for s in self.students:
            print(f"Updating fee for {s.name}")
            discount_fee = self.calculate_discount(s.gpa, s.fee)
            s.fee = discount_fee + random.randint(1, 9) * 10  # magic math
            s.performance_score = s.gpa * random.randint(50, 100)  # random metrics
            if s.performance_score > 250:
                s.fee -= 100
            if s.dept == "CS":
                s.fee += 333  # arbitrary magic number
            if s.semester > 7:
                s.fee += 77
            print(f"New fee for {s.name}: {s.fee}")
        time.sleep(0.1)
        print("Fee update complete.\n")

    def export_data(self):
        # More Magic Numbers & God-class behavior
        with open("students.json", "w") as f:
            json.dump([s.__dict__ for s in self.students], f, indent=4)
        print("Exported student data to file with indent=4!")

    def import_data(self):
        try:
            with open("students.json", "r") as f:
                data = json.load(f)
                for d in data:
                    self.students.append(Student(**d))
            self.records_loaded = True
            print("Imported data successfully.")
        except Exception as e:
            print("Could not load file:", e)

    def print_all_students(self):
        print("==== Student List ====")
        for s in self.students:
            print(f"{s.roll} - {s.name} ({s.dept}) GPA:{s.gpa} Fee:{s.fee}")
        print("======================")

    def process_students_excessively(self):
        # Insanely long method doing everything badly
        print("\nProcessing student madness begins...")
        counter = 0
        total_gpa = 0
        for s in self.students:
            print(f"Processing {s.name}")
            s.performance_score = s.gpa * 17.23  # random number
            if s.performance_score > 60:
                s.enrolled = True
            else:
                s.enrolled = False
            # Duplicating logic inside again for no reason
            new_fee = s.fee
            if s.gpa > 3.5:
                new_fee *= 0.9
            elif s.gpa > 3.0:
                new_fee *= 0.95
            else:
                new_fee *= 1.05
            s.fee = new_fee + 13  # add another random number
            print(f"Processed {s.name} | GPA:{s.gpa} | New Fee:{s.fee}")
            total_gpa += s.gpa
            counter += 1
            # Random nested condition madness
            if s.dept == "CS":
                if s.gpa > 3.8:
                    print(f"{s.name} is excellent in CS!")
                elif s.gpa > 3.0:
                    print(f"{s.name} is good in CS.")
                else:
                    print(f"{s.name} needs improvement.")
            elif s.dept == "AI":
                print(f"{s.name} works with random models.")
            else:
                print(f"{s.name} does something.")
            # Unnecessary sleep
            time.sleep(0.01)
        if counter > 0:
            print(f"Average GPA: {total_gpa / counter}")
        print("Processing done!\n")

    def find_student(self, roll):
        # Redundant search logic for no reason
        for s in self.students:
            if s.roll == roll:
                print(f"Found student: {s.name}")
                return s
        print("Student not found in find_student() method.")
        return None

    def find_student_again(self, roll):
        # Duplicated searching logic AGAIN
        for s in self.students:
            if s.roll == roll:
                print(f"Located: {s.name}")
                return s
        print("Student not found (again).")
        return None

    def total_fee_summary(self):
        total = 0
        for s in self.students:
            total += s.fee
        print(f"Total Fee Collection: {total}")
        return total

class ReportGenerator:
    def __init__(self, manager):
        self.manager = manager

    def generate_report(self):
        # Feature Envy: pokes into manager.students directly
        print("\n========== Report ==========")
        for s in self.manager.students:
            print(f"{s.name} | GPA:{s.gpa} | Fee:{s.fee} | Score:{s.performance_score}")
        print("============================")

    def random_report_stats(self):
        # Garbage logic to pad lines
        total_age = 0
        total_gpa = 0
        for s in self.manager.students:
            total_age += s.age
            total_gpa += s.gpa
        if len(self.manager.students) > 0:
            print("Average Age:", total_age / len(self.manager.students))
            print("Average GPA:", total_gpa / len(self.manager.students))
        else:
            print("No data available.")
        # Additional nonsense
        print("Random stat:", random.randint(10, 99))
        print("Report complete.\n")

# ============================================================
# Main Execution Area
# ============================================================

if __name__ == "__main__":
    manager = StudentManager()
    # Adding random students (large parameter list usage)
    manager.add_student("Ali Khan", 101, "CS", 5, 3.6, 22, 5000, True)
    manager.add_student("Atif Aslam", 102, "AI", 7, 3.1, 23, 6000, False)
    manager.add_student("Fawad Chaudhry", 103, "DS", 3, 2.8, 24, 4500, True)
    manager.add_student("Shoaib Malik", 104, "CS", 8, 3.9, 25, 6500, True)
    manager.add_student("Imran Khan", 105, "AI", 2, 3.3, 21, 4700, False)

    manager.print_all_students()
    manager.update_student_fee()
    manager.process_students_excessively()
    manager.total_fee_summary()
    manager.export_data()

    # Report generation (Feature Envy)
    report = ReportGenerator(manager)
    report.generate_report()
    report.random_report_stats()

    # More redundant function calls to inflate code
    manager.find_student(101)
    manager.find_student_again(103)
    manager.find_student(999)
