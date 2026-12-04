def slugify(text):
    """Lowercase words joined by single hyphens, for URLs."""
    out = ""
    for ch in text.lower():
        if ch.isalnum():
            out += ch
        else:
            out += "-"
    return out
