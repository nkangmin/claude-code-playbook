def paginate(items, page, size):
    """Return the items on a 1-based page."""
    start = page * size
    return items[start:start + size]


def page_count(total, size):
    return total // size
