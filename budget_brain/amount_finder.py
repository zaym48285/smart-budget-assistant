"""Finds the rupee amount in an expense sentence, such as 500 in "500 ka petrol dalwaya"."""
import re

# Every number word the app understands, with its common spellings and its value.
NUMBER_WORDS = [
    (["ek", "aik", "one"], 1),
    (["do", "two"], 2),
    (["teen", "three"], 3),
    (["char", "chaar", "four"], 4),
    (["paanch", "panch", "panj", "five"], 5),
    (["chhe", "chay", "che", "chhay", "six"], 6),
    (["saat", "seven"], 7),
    (["aath", "eight"], 8),
    (["nau", "nine"], 9),
    (["das", "dus", "ten"], 10),
    (["gyarah", "gyara", "eleven"], 11),
    (["baarah", "barah", "bara", "twelve"], 12),
    (["terah", "thirteen"], 13),
    (["chaudah", "fourteen"], 14),
    (["pandrah", "pandra", "fifteen"], 15),
    (["solah", "sixteen"], 16),
    (["satrah", "seventeen"], 17),
    (["atharah", "athara", "eighteen"], 18),
    (["unnees", "unees", "nineteen"], 19),
    (["bees", "twenty"], 20),
    (["pachees", "pachis", "pachchees"], 25),
    (["tees", "thirty"], 30),
    (["chalees", "chalis", "forty"], 40),
    (["pachaas", "pachas", "fifty"], 50),
    (["saath", "sixty"], 60),
    (["sattar", "seventy"], 70),
    (["assi", "eighty"], 80),
    (["nabbay", "nabbe", "ninety"], 90),
    (["dedh", "deedh"], 1.5),
    (["dhai", "dhaai", "adhai", "arhai"], 2.5),
    (["sau", "so", "hundred"], 100),
    (["hazar", "hazaar", "hzar", "hajar", "thousand"], 1000),
    (["lakh", "lac", "lakhs"], 100000),
]
# Words that change the next number: sava sau = 125, sarhe teen = 3.5, paune do sau = 175.
NUMBER_CHANGERS = {"sava": 0.25, "sawa": 0.25, "sarhe": 0.5, "sadhe": 0.5, "saade": 0.5, "paune": -0.25, "pone": -0.25}
# Words that also mean something else ("do" = give, "so", "saath" = with), so alone they are not an amount.
UNSURE_ALONE = {"do", "so", "one", "ek", "aik", "saath", "che"}

CURRENCY_WORDS = {"rs", "pkr", "rupay", "rupaye", "rupees", "rupee", "rupe"}
PRICE_WORDS_AFTER = {"ka", "ke", "ki", "ko", "k", "mein", "me", "main", "se", "lag", "lage", "lagay", "lagey",
                     "diye", "diya", "di", "liye", "liya", "li", "only", "total"}
PRICE_WORDS_BEFORE = {"for", "paid", "cost", "costs", "charged", "was", "is", "of", "total", "me", "mein", "pe", "ke"}
QUANTITY_WORDS = {"kg", "kilo", "g", "gram", "grams", "litre", "liter", "ltr", "dozen", "packet", "packets",
                  "plate", "plates", "piece", "pieces", "pcs", "din", "day", "days", "baje", "bje", "am", "pm",
                  "log", "bande", "people", "x", "kilometer", "km"}

WORD_VALUES = {spelling: value for spellings, value in NUMBER_WORDS for spelling in spellings}
MULTIPLIERS = {spelling for spelling, value in WORD_VALUES.items() if value >= 100}
TOKEN = re.compile(r"\d[\d,]*(?:\.\d+)?(?:k\b)?|[a-z]+")


def split_into_tokens(sentence):
    """Splits a sentence into lowercase words and numbers, keeping '1,500' and '2.5k' whole."""
    return [token.rstrip(",") for token in TOKEN.findall(sentence.lower())]


def digit_value(token):
    """Returns the value of a digit token such as '1,500' or '2.5k', or None for a word."""
    if not token[0].isdigit():
        return None
    number = float(token.rstrip("k").replace(",", ""))
    return number * 1000 if token.endswith("k") else number


def is_number_part(tokens, position):
    """Says whether the token belongs to a written number: a number word, sava/sarhe/paune, or '2' before 'hazar'."""
    token = tokens[position]
    next_token = tokens[position + 1] if position + 1 < len(tokens) else ""
    return token in WORD_VALUES or token in NUMBER_CHANGERS or (digit_value(token) is not None and next_token in MULTIPLIERS)


def words_value(tokens):
    """Adds up a run of number tokens, such as ['paune', 'do', 'sau'] = 175 or ['ek', 'hazar', 'paanch', 'sau'] = 1500."""
    total, current, change = 0, 0, 0
    for token in tokens:
        if token in NUMBER_CHANGERS:
            change = NUMBER_CHANGERS[token]
        elif token in MULTIPLIERS:
            current = ((current or 1) + change) * WORD_VALUES[token]
            change = 0
            if WORD_VALUES[token] > 100:
                total, current = total + current, 0
        elif token != "and":
            current += WORD_VALUES.get(token) or digit_value(token)
    return total + current + change


def word_run_end(tokens, start):
    """Returns where a run of number words that begins at start ends, allowing 'and' inside it."""
    end = start
    while end < len(tokens) and (is_number_part(tokens, end) or
                                 (tokens[end] == "and" and end > start and end + 1 < len(tokens) and is_number_part(tokens, end + 1))):
        end += 1
    return end


def find_candidates(tokens, use_number_words):
    """Lists every possible amount in the tokens as (value, start, end)."""
    candidates, position = [], 0
    while position < len(tokens):
        if use_number_words and is_number_part(tokens, position):
            end = word_run_end(tokens, position)
            run = tokens[position:end]
            if not (len(run) == 1 and run[0] in UNSURE_ALONE):
                candidates.append((words_value(run), position, end))
            position = end
            continue
        if digit_value(tokens[position]) is not None:
            candidates.append((digit_value(tokens[position]), position, position + 1))
        position += 1
    return [candidate for candidate in candidates if candidate[0] >= 1 and candidate[0] == int(candidate[0])]


def price_score(tokens, start, end):
    """Scores how much the words around a number suggest it is the price, such as 'Rs' before or 'ka' after."""
    before = tokens[start - 1] if start > 0 else ""
    after = tokens[end] if end < len(tokens) else ""
    score = 3 if before in CURRENCY_WORDS or after in CURRENCY_WORDS else 0
    score += 2 if after in PRICE_WORDS_AFTER else 0
    score += 1 if before in PRICE_WORDS_BEFORE else 0
    return score - 4 if after in QUANTITY_WORDS else score


def find_amount(sentence, use_number_words=True):
    """Returns the amount in whole rupees, or None if no amount is found."""
    tokens = split_into_tokens(sentence)
    candidates = find_candidates(tokens, use_number_words)
    if not candidates:
        return None
    value, _, _ = max(candidates, key=lambda candidate: (price_score(tokens, candidate[1], candidate[2]), candidate[0]))
    return int(value)
