"""Scores find_amount on a sentences CSV file, separately for digits and words. Prints no sentences.

Use: python score_amount_finder.py private_data/validation_sentences.csv
"""
import sys

import pandas as pd

from budget_brain.amount_finder import digit_value, find_amount, split_into_tokens


def written_in_digits(sentence, amount):
    """Says whether the amount appears in the sentence as digits, such as 1,500 or 2.5k."""
    return any(digit_value(token) == amount for token in split_into_tokens(sentence))


def score_table(sentences):
    """Returns the share of correct amounts for digits, words and all, with and without number words."""
    sentences["written_as"] = ["digits" if written_in_digits(sentence, amount) else "words"
                               for sentence, amount in zip(sentences.sentence, sentences.amount)]
    for use_number_words in (True, False):
        column = "with number words" if use_number_words else "without number words"
        sentences[column] = [find_amount(sentence, use_number_words) == amount
                             for sentence, amount in zip(sentences.sentence, sentences.amount)]
    by_style = sentences.groupby("written_as")[["with number words", "without number words"]].mean()
    by_style.loc["all"] = sentences[["with number words", "without number words"]].mean()
    by_style["sentences"] = sentences.groupby("written_as").size().reindex(by_style.index, fill_value=len(sentences))
    return by_style


def source_note(sentences):
    """Returns a note saying where the sentences came from, such as AI-generated."""
    sources = sorted(sentences.source.unique())
    if sources == ["ai_generated"]:
        return "Note: these sentences are AI-generated, not written by classmates."
    return f"Sentence sources: {', '.join(sources)}"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Use: python score_amount_finder.py path/to/sentences.csv")
    sentences = pd.read_csv(sys.argv[1])
    table = score_table(sentences)
    print(f"Amount finder score on {sys.argv[1]} (share of sentences with the right amount)\n")
    print(table.to_string(formatters={"with number words": "{:.1%}".format, "without number words": "{:.1%}".format}))
    print(f"\n{source_note(sentences)}")
    wrong_rows = [row + 2 for row in sentences.index[~sentences["with number words"]]]
    print(f"Wrong rows (file row numbers): {wrong_rows or 'none'}")
