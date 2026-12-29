"""Text helpers for Digipay Persian UI values."""

from __future__ import annotations

PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
ARABIC_LETTERS = str.maketrans({"ي": "ی", "ك": "ک"})


def only_digits(value: str) -> str:
    return "".join(ch for ch in value.translate(PERSIAN_DIGITS) if ch.isdigit())


def normalize_fa(value: str) -> str:
    return value.translate(PERSIAN_DIGITS).translate(ARABIC_LETTERS)


def to_persian_digits(value: str) -> str:
    return value.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


def rial_label(amount: int) -> str:
    return f"{amount:,}".replace(",", "٬") + " ریال"
