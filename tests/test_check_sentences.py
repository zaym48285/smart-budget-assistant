"""Checks that check_sentences.py finds each kind of problem by row number."""
import pandas as pd

from check_sentences import check_sentences_file

PLACEHOLDER_ROWS = [
    ["row a", "500", "food", "classmate", "W01"],
    ["row b", "250", "transport", "classmate", "W01"],
    ["ROW  A", "100", "bills", "classmate", "W02"],
    ["row c", "abc", "foood", "classmate", "W02"],
    ["row d", "-5", "rent", "", "W02"],
]


def write_csv(tmp_path, rows):
    """Writes placeholder rows to a CSV file and returns its path."""
    csv_path = tmp_path / "sentences.csv"
    pd.DataFrame(rows, columns=["sentence", "amount", "category", "source", "writer_id"]).to_csv(csv_path, index=False)
    return csv_path


def test_clean_file_has_no_problems(tmp_path, capsys):
    """A clean file reports zero problems."""
    assert check_sentences_file(write_csv(tmp_path, PLACEHOLDER_ROWS[:2])) == 0
    assert "Invalid amounts: OK" in capsys.readouterr().out


def test_each_problem_is_found_by_row_number(tmp_path, capsys):
    """Repeats, wrong categories, bad amounts and missing values are reported by row."""
    assert check_sentences_file(write_csv(tmp_path, PLACEHOLDER_ROWS)) == 4
    report = capsys.readouterr().out
    assert "Repeated sentences: rows 2, 4" in report
    assert "Wrong category names: rows 5" in report
    assert "Invalid amounts: rows 5, 6" in report
    assert "Missing source: rows 6" in report


def test_report_never_prints_sentences(tmp_path, capsys):
    """The report shows row numbers only, never the sentence text."""
    check_sentences_file(write_csv(tmp_path, PLACEHOLDER_ROWS))
    assert "row a" not in capsys.readouterr().out.lower()
