"""Version range matching, a subset of npm semver."""


def parse(version):
    """'1.2.3-beta.1' -> (1, 2, 3, ('beta', 1))"""
    main, _, pre = version.partition("-")
    major, minor, patch = (int(x) for x in main.split("."))
    return major, minor, patch, tuple(int(p) if p.isdigit() else p for p in pre.split(".")) if pre else ()


def satisfies(version, rng):
    """True if version is inside the range. Only exact versions work so far."""
    return parse(version) == parse(rng)
