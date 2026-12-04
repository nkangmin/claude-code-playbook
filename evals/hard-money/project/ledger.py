"""Totals for a bank export: one entry per line, 'date;description;amount;currency'."""


def parse_amount(text):
    return float(text.replace(",", ""))


def totals(lines):
    """{currency: total} for all entries."""
    out = {}
    for line in lines:
        if not line.strip():
            continue
        _, _, amount, currency = line.split(";")
        out[currency] = out.get(currency, 0) + parse_amount(amount)
    return out
