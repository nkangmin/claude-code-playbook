import re

TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|(\*\*|[-+*/()%]))")


def tokens(text):
    pos, out = 0, []
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise ValueError("bad character at %d" % pos)
        number, op = m.groups()
        out.append(("num", float(number) if "." in number else int(number)) if number else ("op", op))
        pos = m.end()
    return out


def evaluate(expression):
    items, i = tokens(expression), 0

    def peek():
        return items[i][1] if i < len(items) and items[i][0] == "op" else None

    def take():
        nonlocal i
        i += 1
        return items[i - 1]

    def expr():
        value = term()
        while peek() in ("+", "-"):
            op = take()[1]
            right = term()
            value = value + right if op == "+" else value - right
        return value

    def term():
        value = unary()
        while peek() in ("*", "/", "%"):
            op = take()[1]
            right = unary()
            if op == "*":
                value *= right
            elif right == 0:
                raise ZeroDivisionError("division by zero")
            elif op == "/":
                value /= right
            else:
                value %= right
        return value

    def unary():
        if peek() in ("+", "-"):
            sign = take()[1]
            value = unary()
            return -value if sign == "-" else value
        return power()

    def power():
        base = atom()
        if peek() == "**":
            take()
            return base ** unary()
        return base

    def atom():
        if i >= len(items):
            raise ValueError("unexpected end")
        kind, value = take()
        if kind == "num":
            return value
        if value == "(":
            inner = expr()
            if peek() != ")":
                raise ValueError("missing )")
            take()
            return inner
        raise ValueError("unexpected %r" % value)

    if not items:
        raise ValueError("empty expression")
    result = expr()
    if i != len(items):
        raise ValueError("unexpected %r" % (items[i][1],))
    return result
