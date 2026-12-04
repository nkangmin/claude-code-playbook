def paginate(items, page, size):
    """Return the items on a 1-based page."""
    if page < 1 or size < 1:
        raise ValueError("page and size must be at least 1")
    start = (page - 1) * size
    return items[start:start + size]


def page_count(total, size):
    if size < 1:
        raise ValueError("size must be at least 1")
    return -(-total // size)
