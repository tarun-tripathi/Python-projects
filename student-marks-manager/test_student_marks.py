import unittest

from student_marks import add_student, assign_grade, average, topper, update_score, valid_score

MARKS = {"Maths": 90, "Science": 80, "English": 70, "Computer": 100}


class StudentMarksTests(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(assign_grade(95), "A+")
        self.assertEqual(assign_grade(90), "A+")
        self.assertEqual(assign_grade(89.9), "A")
        self.assertEqual(assign_grade(55), "D")
        self.assertEqual(assign_grade(10), "F")

    def test_score_validation(self):
        self.assertEqual(valid_score("75"), 75.0)
        for bad in ("-1", "101", "abc"):
            with self.assertRaises(ValueError):
                valid_score(bad)

    def test_average_and_update(self):
        students = {}
        add_student(students, "asha", MARKS)
        self.assertEqual(average(students["Asha"]), 85.0)
        update_score(students, "Asha", "english", 100)
        self.assertEqual(average(students["Asha"]), 92.5)

    def test_duplicate_and_missing(self):
        students = {}
        add_student(students, "Ravi", MARKS)
        with self.assertRaises(ValueError):
            add_student(students, "ravi", MARKS)
        with self.assertRaises(KeyError):
            update_score(students, "Nobody", "Maths", 50)

    def test_topper(self):
        students = {}
        add_student(students, "A", {"Maths": 50, "Science": 50, "English": 50, "Computer": 50})
        add_student(students, "B", MARKS)
        self.assertEqual(topper(students), "B")
        self.assertIsNone(topper({}))


if __name__ == "__main__":
    unittest.main()
