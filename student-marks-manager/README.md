# Student Marks Manager

A command-line academic record utility. Add students, enter marks for four subjects, update scores later, and get a formatted report with each student's average, letter grade and the class topper.

## Features

- Add students with marks in Maths, Science, English and Computer
- Input validation: scores must be numbers between 0 and 100, duplicate names are rejected
- Update a single subject score at any time
- Report with average, grade (A+ to F) and class topper

## Concepts demonstrated

- Iterative loops (menu loop, input-retry loop)
- Conditional branching for grade bands
- Dictionaries of dictionaries to store records
- Functions that are separate from input/output, so they are easy to test

## Grade bands

| Average | Grade |
|:--|:--|
| 90 and above | A+ |
| 80 to 89 | A |
| 70 to 79 | B |
| 60 to 69 | C |
| 50 to 59 | D |
| Below 50 | F |

## Run it

```bash
python student_marks.py
```

## Run the tests

```bash
python -m unittest -v
```

## Sample report

```
Name              Maths  Science  English Computer   Average  Grade
-------------------------------------------------------------------
Asha               90.0     80.0    100.0    100.0     92.50     A+

Topper: Asha (92.50)
```
