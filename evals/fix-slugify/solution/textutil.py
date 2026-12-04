import re


def slugify(text):
    """Lowercase words joined by single hyphens, for URLs."""
    return "-".join(w for w in re.split(r"[^\w]+|_", text.lower()) if w)
