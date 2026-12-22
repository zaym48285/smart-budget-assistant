"""Checks one sentences CSV file and reports problems by row number, never by sentence.

Use: python check_sentences.py private_data/training_sentences.csv
"""
import sys

import pandas as pd

REQUIRED_COLUMNS = ["sentence", "amount", "category", "source", "writer_id"]
CATEGORIES = ["food", "transport", "bills", "rent", "shopping", "health", "education", "other"]


def file_row_numbers(problem_rows):
    """Turns table positions into row numbers as seen in the file (header is row 1)."""
    return [position + 2 for position in problem_rows[problem_rows].index]


def find_missing_values(sentences):
    """Returns, for each column, the rows where the value is empty."""
    missing_by_column = {}
    for column in REQUIRED_COLUMNS:
        empty_rows = sentences[column].isna() | (sentences[column].astype(str).str.strip() == "")
        if empty_rows.any():
            missing_by_column[column] = file_row_numbers(empty_rows)
    return missing_by_column


def find_repeated_sentences(sentences):
    """Returns rows whose sentence appears more than once, ignoring case and spaces."""
    simple_sentences = sentences["sentence"].astype(str).str.lower().str.split().str.join(" ")
    return file_row_numbers(simple_sentences.duplicated(keep=False) & sentences["sentence"].notna())


def find_wrong_categories(sentences):
    """Returns rows whose category is not one of the eight allowed names."""
    return file_row_numbers(~sentences["category"].isin(CATEGORIES) & sentences["category"].notna())


def find_invalid_amounts(sentences):
    """Returns rows whose amount is not a positive whole number."""
    amounts = pd.to_numeric(sentences["amount"], errors="coerce")
    invalid_rows = amounts.isna() | (amounts <= 0) | (amounts % 1 != 0)
    return file_row_numbers(invalid_rows & sentences["amount"].notna())


def print_problem(title, row_numbers):
    """Prints one kind of problem with its row numbers, or OK when there are none."""
    print(f"{title}: {'OK' if not row_numbers else 'rows ' + ', '.join(map(str, row_numbers))}")


def check_sentences_file(csv_path):
    """Prints a full report for one CSV file and returns the number of problem types found."""
    sentences = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in sentences.columns]
    if missing_columns:
        print(f"Missing columns: {', '.join(missing_columns)}")
        return 1
    missing_values = find_missing_values(sentences)
    problems = {
        "Repeated sentences": find_repeated_sentences(sentences),
        "Wrong category names": find_wrong_categories(sentences),
        "Invalid amounts": find_invalid_amounts(sentences),
    }
    print(f"Checked {len(sentences)} rows in {csv_path}\n")
    if not missing_values:
        print_problem("Missing values", [])
    for column, row_numbers in missing_values.items():
        print_problem(f"Missing {column}", row_numbers)
    for title, row_numbers in problems.items():
        print_problem(title, row_numbers)
    print("\nCount per category:")
    print(sentences["category"].value_counts().reindex(CATEGORIES, fill_value=0).to_string())
    print("\nCount per writer:")
    print(sentences["writer_id"].value_counts().sort_index().to_string())
    return len(missing_values) + sum(1 for row_numbers in problems.values() if row_numbers)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Use: python check_sentences.py path/to/sentences.csv")
    problem_count = check_sentences_file(sys.argv[1])
    print("\nNo problems found." if problem_count == 0 else f"\n{problem_count} kind(s) of problem found.")
