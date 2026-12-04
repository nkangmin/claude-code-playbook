"""Version range matching, a subset of npm semver."""
import re

VERSION = re.compile(r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")
PARTIAL = re.compile(r"^v?(\d+|[xX*])(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


def parse(version):
    """'1.2.3-beta.1' -> (1, 2, 3, ('beta', 1))"""
    m = VERSION.match(version.strip())
    if not m:
        raise ValueError("bad version: %r" % version)
    pre = m.group(4)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)),
            tuple(int(p) if p.isdigit() else p for p in pre.split(".")) if pre else ())


def _pre_key(pre):
    if not pre:
        return (1,)
    return (0,) + tuple((0, p, "") if isinstance(p, int) else (1, 0, p) for p in pre) + ((-1, 0, ""),)


def _key(v):
    return v[:3] + (_pre_key(v[3]),)


def compare(a, b):
    ka, kb = _key(parse(a)), _key(parse(b))
    return (ka > kb) - (ka < kb)


def _cmp(a, b):
    ka, kb = _key(a), _key(b)
    return (ka > kb) - (ka < kb)


def _partial(text):
    m = PARTIAL.match(text)
    if not m:
        raise ValueError("bad range part: %r" % text)
    nums = [None if g is None or g in "xX*" else int(g) for g in m.groups()[:3]]
    for i in range(1, 3):
        if nums[i - 1] is None:
            nums[i] = None
    pre = m.group(4)
    return nums, tuple(int(p) if p.isdigit() else p for p in pre.split(".")) if pre else ()


def _expand(token):
    """One range token -> list of (op, version tuple)."""
    m = re.match(r"^(\^|~|>=|<=|>|<|=)?(.*)$", token)
    op, rest = m.group(1) or "", m.group(2)
    if not rest:
        raise ValueError("bad range part: %r" % token)
    (ma, mi, pa), pre = _partial(rest)
    if ma is None:
        return [] if op in ("", "=", ">=", "<=") else [("<", (0, 0, 0, ()))]
    lo = (ma, mi or 0, pa or 0, pre)
    if op == "^":
        if ma > 0 or mi is None:
            hi = (ma + 1, 0, 0, ())
        elif mi > 0 or pa is None:
            hi = (0, mi + 1, 0, ())
        else:
            hi = (0, 0, pa + 1, ())
        return [(">=", lo), ("<", hi)]
    if op == "~":
        hi = (ma + 1, 0, 0, ()) if mi is None else (ma, mi + 1, 0, ())
        return [(">=", lo), ("<", hi)]
    if mi is None or pa is None:  # x-range
        hi = (ma + 1, 0, 0, ()) if mi is None else (ma, mi + 1, 0, ())
        if op in ("", "="):
            return [(">=", lo), ("<", hi)]
        if op == ">":
            return [(">=", hi)]
        if op == "<=":
            return [("<", hi)]
        return [(op, lo)]
    return [(op or "=", lo)]


def _set(text):
    text = text.strip()
    hyphen = re.match(r"^(\S+)\s+-\s+(\S+)$", text)
    if hyphen:
        return _expand(">=" + hyphen.group(1)) + _expand("<=" + hyphen.group(2))
    tokens = re.sub(r"(>=|<=|>|<|=|\^|~)\s+", r"\1", text).split()
    out = []
    for token in tokens or ["*"]:
        out += _expand(token)
    return out


OPS = {"=": lambda c: c == 0, ">": lambda c: c > 0, ">=": lambda c: c >= 0, "<": lambda c: c < 0, "<=": lambda c: c <= 0}


def satisfies(version, rng):
    v = parse(version)
    sets = [_set(part) for part in rng.split("||")]
    for comparators in sets:
        if not all(OPS[op](_cmp(v, bound)) for op, bound in comparators):
            continue
        if v[3] and not any(bound[3] and bound[:3] == v[:3] for _, bound in comparators):
            continue
        return True
    return False
