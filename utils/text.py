"""Text helpers for Digipay Persian UI values."""

from __future__ import annotations

PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def only_digits(value: str) -> str:
    return "".join(ch for ch in value.translate(PERSIAN_DIGITS) if ch.isdigit())
