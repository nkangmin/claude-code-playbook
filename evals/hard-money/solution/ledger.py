"""Totals for a bank export: one entry per line, 'date;description;amount;currency'."""
import csv
import re
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
NUMBER = re.compile(r"^\d{1,3}(,\d{3})+(\.\d+)?$|^\d+(\.\d+)?$|^\.\d+$")


def parse_amount(text):
    s = text.strip()
    sign = 1
    if s.startswith("(") and s.endswith(")"):
        s, sign = s[1:-1].strip(), -1
    elif s.endswith("-") and s[:-1] and s[0] not in "+-":
        s, sign = s[:-1], -1
    elif s[:1] and s[0] in "+-":
        s, sign = s[1:], (-1 if s[0] == "-" else 1)
    if not NUMBER.match(s):
        raise ValueError("bad amount: %r" % text)
    value = Decimal(s.replace(",", "")).quantize(CENT, rounding=ROUND_HALF_UP)
    return -value if sign < 0 else value


def totals(lines):
    """{currency: total} for all entries, exact to the cent."""
    out = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        fields = next(csv.reader([line], delimiter=";"))
        if len(fields) != 4:
            raise ValueError("line %d: expected 4 fields" % number)
        currency = fields[3].strip().upper()
        if not re.match(r"^[A-Z]{3}$", currency):
            raise ValueError("line %d: bad currency %r" % (number, fields[3]))
        try:
            amount = parse_amount(fields[2])
        except ValueError as error:
            raise ValueError("line %d: %s" % (number, error)) from None
        out[currency] = out.get(currency, Decimal("0.00")) + amount
    return out
