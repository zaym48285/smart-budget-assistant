"""Checks that find_amount reads amounts in digits, in words and with two numbers."""
import pytest

from budget_brain.amount_finder import find_amount


@pytest.mark.parametrize("sentence, amount", [
    ("500 ka petrol dalwaya", 500),
    ("Rs 500 ka khana", 500),
    ("Rs.500/- ki dawai", 500),
    ("bijli ka bill 1,500 diya", 1500),
    ("rent 5k", 5000),
    ("shopping 2.5k ki", 2500),
])
def test_digits(sentence, amount):
    """Digits in every common style are read."""
    assert find_amount(sentence) == amount


@pytest.mark.parametrize("sentence, amount", [
    ("paanch sau ka petrol", 500),
    ("panch sau ki chai", 500),
    ("ek hazar ka wifi package", 1000),
    ("ek hazaar ka recharge", 1000),
    ("do lakh ki gaari ki repair", 200000),
    ("do hazar paanch sau doctor ko diye", 2500),
    ("ek sau rupay diye", 100),
    ("spent five hundred on shawarma", 500),
    ("paid two hundred fifty for lab manual", 250),
])
def test_number_words(sentence, amount):
    """Number words with common spellings are read."""
    assert find_amount(sentence) == amount


@pytest.mark.parametrize("sentence, amount", [
    ("dhai hazar ki fees", 2500),
    ("dedh sau ka samosa", 150),
    ("sava sau ka juice", 125),
    ("paune do sau ki chai", 175),
    ("sarhe teen hazar ka kiraya", 3500),
])
def test_special_words(sentence, amount):
    """dhai, dedh, sava, paune and sarhe change the number correctly."""
    assert find_amount(sentence) == amount


@pytest.mark.parametrize("sentence, amount", [
    ("2 burger 500 ke", 500),
    ("5 kg aata liya 720 ka", 720),
    ("2 kg chicken for 1380", 1380),
    ("Rs 300 ke 2 samosay", 300),
])
def test_two_numbers(sentence, amount):
    """When there are two numbers, the price is chosen using nearby words."""
    assert find_amount(sentence) == amount


@pytest.mark.parametrize("sentence", ["petrol dalwaya", "de do yaar", "so tired today", ""])
def test_no_amount_gives_none(sentence):
    """Sentences without an amount return None, even with words like 'do' or 'so'."""
    assert find_amount(sentence) is None


def test_number_words_can_be_switched_off():
    """With use_number_words=False only digits are read."""
    assert find_amount("paanch sau ka petrol", use_number_words=False) is None
    assert find_amount("500 ka petrol", use_number_words=False) == 500
