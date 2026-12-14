"""Student Marks Manager.

A command-line academic record utility driven by loops and conditional
branching: add students, update scores, compute averages and grades.
"""

SUBJECTS = ["Maths", "Science", "English", "Computer"]
GRADE_BANDS = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F")]


def assign_grade(average):
    """Return the letter grade for an average using conditional branching."""
    for minimum, grade in GRADE_BANDS:
        if average >= minimum:
            return grade
    return "F"


def valid_score(text):
    """Convert text to a score between 0 and 100, or raise ValueError."""
    score = float(text)
    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")
    return score


def average(marks):
    return sum(marks.values()) / len(marks) if marks else 0.0


def add_student(students, name, marks):
    name = name.strip().title()
    if not name:
        raise ValueError("Name cannot be empty")
    if name in students:
        raise ValueError(f"{name} already exists. Use 'update' to change scores")
    students[name] = dict(marks)
    return name


def update_score(students, name, subject, score):
    name = name.strip().title()
    subject = subject.strip().title()
    if name not in students:
        raise KeyError(f"No student named {name}")
    if subject not in SUBJECTS:
        raise KeyError(f"Subject must be one of {', '.join(SUBJECTS)}")
    students[name][subject] = score


def topper(students):
    if not students:
        return None
    return max(students, key=lambda name: average(students[name]))


def report(students):
    if not students:
        return "No students yet."
    header = f"{'Name':<14}" + "".join(f"{s:>9}" for s in SUBJECTS) + f"{'Average':>10}{'Grade':>7}"
    lines = [header, "-" * len(header)]
    for name, marks in sorted(students.items()):
        avg = average(marks)
        row = f"{name:<14}" + "".join(f"{marks[s]:>9.1f}" for s in SUBJECTS)
        lines.append(row + f"{avg:>10.2f}{assign_grade(avg):>7}")
    best = topper(students)
    lines.append(f"\nTopper: {best} ({average(students[best]):.2f})")
    return "\n".join(lines)


def read_marks():
    marks = {}
    for subject in SUBJECTS:
        while True:
            try:
                marks[subject] = valid_score(input(f"  {subject} marks (0-100): "))
                break
            except ValueError as err:
                print(f"  Invalid input: {err}")
    return marks


def main():
    students = {}
    while True:
        print("\n=== Student Marks Manager ===")
        print("1. Add student\n2. Update a score\n3. Show report\n4. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            try:
                name = input("Student name: ")
                print("Enter marks:")
                print(f"Added {add_student(students, name, read_marks())}.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            try:
                name = input("Student name: ")
                subject = input(f"Subject ({', '.join(SUBJECTS)}): ")
                update_score(students, name, subject, valid_score(input("New score: ")))
                print("Score updated.")
            except (ValueError, KeyError) as err:
                print(f"Error: {err.args[0]}")
        elif choice == "3":
            print("\n" + report(students))
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
