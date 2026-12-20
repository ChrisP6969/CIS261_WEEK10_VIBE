# Christopher Parker
# CIS261
# VIBE Coding

import csv
import os
import sys


STUDENT_FILE = "student_grades.txt"


class Student:
    """Store a student's identity, test scores, average, and letter grade."""

    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.id = student_id
        self.test_scores = normalize_scores(test_scores)
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)

    def update_scores(self, test_scores):
        self.test_scores = normalize_scores(test_scores)
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)


def calculate_grade(score):
    """Return the letter grade for a score from 0 to 100."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def calculate_average(scores):
    """Return the average of a student's scores."""
    return sum(scores) / len(scores)


def get_score(test_number=None):
    """Prompt until the user enters a valid test score."""
    prompt = (
        f"Enter test score {test_number} (0-100): "
        if test_number is not None
        else "Enter the test score (0-100): "
    )
    while True:
        try:
            score = float(input(prompt))
        except ValueError:
            print("Please enter a number.")
            continue

        if 0 <= score <= 100:
            return score
        print("The score must be between 0 and 100.")


def get_student_scores():
    """Collect one student's three test scores."""
    return [get_score(number) for number in range(1, 4)]


def find_student(records, name):
    """Find a student's stored name without regard to capitalization."""
    return next(
        (stored_name for stored_name in records if stored_name.casefold() == name.casefold()),
        None,
    )


def normalize_scores(value):
    """Convert a stored score or score list to a three-score list."""
    if isinstance(value, (list, tuple)):
        scores = list(value)
    elif isinstance(value, Student):
        scores = value.test_scores
    else:
        scores = [value]

    if len(scores) == 1:
        scores = scores * 3
    if len(scores) != 3:
        raise ValueError("A student record must contain three test scores.")
    return [float(score) for score in scores]


def display_student(name, scores):
    """Print one student's score and calculated grade."""
    scores = normalize_scores(scores)
    average = calculate_average(scores)
    print(
        f"{name}: Test 1={scores[0]:g}, Test 2={scores[1]:g}, "
        f"Test 3={scores[2]:g}, Average={average:g}, Grade={calculate_grade(average)}"
    )


def display_all_students(records):
    """Display all student records in a formatted table."""
    if not records:
        print("No student records to display.")
        return

    print(
        f"\n{'Name':<20} {'ID':<12} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>8} {'Grade':>6}"
    )
    print("-" * 76)
    for name, student in sorted(records.items(), key=lambda record: record[0].casefold()):
        scores = normalize_scores(student)
        if isinstance(student, Student):
            student_id = student.id
            average = student.average
            grade = student.grade
        else:
            student_id = ""
            average = calculate_average(scores)
            grade = calculate_grade(average)
        print(
            f"{name:<20} {student_id:<12} {scores[0]:>8g} {scores[1]:>8g} "
            f"{scores[2]:>8g} {average:>8.2f} {grade:>6}"
        )


def display_class_statistics(records):
    """Display highest, lowest, and class-average statistics."""
    if not records:
        print("No student records available.")
        return

    averages = []
    for name, student in records.items():
        average = (
            student.average
            if isinstance(student, Student)
            else calculate_average(normalize_scores(student))
        )
        averages.append((name, average))
    highest_name, highest = max(averages, key=lambda record: record[1])
    lowest_name, lowest = min(averages, key=lambda record: record[1])
    class_average = sum(average for _, average in averages) / len(averages)

    print(f"Highest average: {highest_name} - {highest:.2f}")
    print(f"Lowest average: {lowest_name} - {lowest:.2f}")
    print(f"Class average: {class_average:.2f}")


def save_records(records, filename=STUDENT_FILE):
    """Save all student records in pipe-delimited text format."""
    with open(filename, "w", encoding="utf-8") as student_file:
        student_file.write("name|id|test1|test2|test3|average|grade\n")
        for name, student in sorted(records.items(), key=lambda record: record[0].casefold()):
            if isinstance(student, Student):
                scores = student.test_scores
                average = student.average
                grade = student.grade
                student_id = student.id
            else:
                scores = normalize_scores(student)
                average = calculate_average(scores)
                grade = calculate_grade(average)
                student_id = ""
            student_file.write(
                f"{name}|{student_id}|{scores[0]:g}|{scores[1]:g}|"
                f"{scores[2]:g}|{average:.2f}|{grade}\n"
            )
    print(f"All records saved to {filename}.")


def load_records(filename=STUDENT_FILE):
    """Load student records from the save file, if it exists."""
    records = {}
    if not os.path.exists(filename):
        return records

    try:
        with open(filename, "r", encoding="utf-8") as student_file:
            for line in student_file:
                line = line.strip()
                if not line:
                    continue

                if "|" in line:
                    row = [part.strip() for part in line.split("|")]
                else:
                    row = next(csv.reader([line]))

                if not row or row[0].strip().casefold() == "name":
                    continue
                if len(row) >= 5:
                    name = row[0].strip()
                    student_id = row[1].strip()
                    score_columns = row[2:5]
                elif len(row) == 4:
                    name = row[0].strip()
                    student_id = ""
                    score_columns = row[1:4]
                elif len(row) == 2:
                    name = row[0].strip()
                    student_id = ""
                    score_columns = [row[1]]
                else:
                    continue

                try:
                    scores = normalize_scores(
                        [float(score) for score in score_columns]
                        if len(score_columns) == 3
                        else float(score_columns[0])
                    )
                except (TypeError, ValueError):
                    continue

                if name and all(0 <= score <= 100 for score in scores):
                    records[name] = Student(name, student_id, scores)
    except (OSError, csv.Error) as error:
        print(f"Could not load {filename}: {error}")
    return records


def get_menu_choice():
    """Read a menu key. ESC exits immediately on interactive terminals."""
    print("Choose an option (ESC to exit): ", end="", flush=True)

    if os.name == "nt":
        try:
            import msvcrt
            key = msvcrt.getwch()
            print(key)
            return "\x1b" if key == "\x1b" else key
        except ImportError:
            pass
    elif sys.stdin.isatty():
        try:
            import termios
            import tty

            fd = sys.stdin.fileno()
            original = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, original)
            print(key)
            return "\x1b" if key == "\x1b" else key
        except (ImportError, OSError, termios.error):
            pass

    return input().strip()


def is_exit_choice(choice):
    """Recognize ESC in direct-key or typed-menu form."""
    return choice in ("\x1b", "9", "esc", "ESC")


def main():
    records = load_records(STUDENT_FILE)
    if os.path.exists(STUDENT_FILE):
        print(f"Loaded records from {STUDENT_FILE}.")

    while True:
        print("\nStudent Records")
        print("1. Add or update a student")
        print("2. Search for a student")
        print("3. Display all students")
        print("4. Display class statistics")
        print("5. Save records")
        print("6. Load records")
        print("7. Exit")
        print("ESC. Exit")

        choice = get_menu_choice().strip()

        if is_exit_choice(choice):
            print("Goodbye.")
            break
        if choice == "1":
            name = input("Enter the student's name: ").strip()
            if not name:
                print("A student name is required.")
                continue

            existing_name = find_student(records, name)
            if existing_name is not None:
                name = existing_name
                print(f"Updating record for {name}.")

            student_id = input("Enter the student ID: ").strip()
            scores = get_student_scores()
            if existing_name is not None:
                if isinstance(records[name], Student):
                    records[name].id = student_id or records[name].id
                    records[name].update_scores(scores)
                else:
                    records[name] = Student(
                        name,
                        student_id,
                        scores,
                    )
            else:
                records[name] = Student(name, student_id, scores)
            print(f"Record saved for {name}.")
        elif choice == "2":
            name = input("Enter the student's name: ").strip()
            existing_name = find_student(records, name)
            if existing_name is None:
                print(f"No record found for {name}.")
            else:
                display_student(existing_name, records[existing_name])
        elif choice == "3":
            display_all_students(records)
        elif choice == "4":
            display_class_statistics(records)
        elif choice == "5":
            try:
                save_records(records)
            except OSError as error:
                print(f"Could not save {STUDENT_FILE}: {error}")
        elif choice == "6":
            try:
                records = load_records(STUDENT_FILE)
                print(f"Records loaded from {STUDENT_FILE}.")
            except OSError as error:
                print(f"Could not load {STUDENT_FILE}: {error}")
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Choose 1 through 7 or press ESC.")


if __name__ == "__main__":
    main()