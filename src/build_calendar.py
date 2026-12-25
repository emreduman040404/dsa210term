"""Build the exam period table from official Sabanci University term dates.

Usage: python src/build_calendar.py reference/exam_periods.csv
Source: https://www.sabanciuniv.edu/en/academic-calendar
Midterms are approximate, where week 1 contains the first day of classes:
first midterms are teaching weeks 5 to 8, second midterms are weeks 9 to 11.
"""
import csv
import sys
from datetime import date, timedelta

# term: first day of classes, last day of classes, finals start, finals end
TERMS = {
    "Spring 2024": (date(2024, 2, 15), date(2024, 5, 29), date(2024, 5, 30), date(2024, 6, 9)),
    "Fall 2024": (date(2024, 9, 23), date(2024, 12, 31), date(2025, 1, 2), date(2025, 1, 12)),
    "Spring 2025": (date(2025, 2, 5), date(2025, 5, 23), date(2025, 5, 24), date(2025, 6, 4)),
    "Fall 2025": (date(2025, 9, 29), date(2026, 1, 3), date(2026, 1, 4), date(2026, 1, 14)),
    "Spring 2026": (date(2026, 2, 16), date(2026, 5, 22), date(2026, 6, 1), date(2026, 6, 10)),
    "Fall 2026": (date(2026, 9, 28), date(2026, 12, 31), date(2027, 1, 4), date(2027, 1, 13)),
}


def main(path):
    with open(path, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["term", "classes_start", "classes_end", "midterm_start",
                         "midterm_end", "second_midterm_start",
                         "second_midterm_end", "finals_start", "finals_end"])
        for term, (first, last, f_start, f_end) in TERMS.items():
            monday = first - timedelta(days=first.weekday())
            writer.writerow([term, first, last, monday + timedelta(weeks=4),
                             monday + timedelta(weeks=8, days=-1),
                             monday + timedelta(weeks=8),
                             monday + timedelta(weeks=11, days=-1), f_start, f_end])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
