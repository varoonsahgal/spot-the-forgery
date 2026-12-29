"""Small helpers for comparing package names."""


def squash(name):
    """A name with case and the separators - _ . removed: 'Fast-CSV' -> 'fastcsv'."""
    return "".join(ch for ch in name.lower() if ch not in "-_.")


def near(a, b):
    """True when two different names are easy to confuse: the same once squashed, or one typing slip apart."""
    if a == b:
        return False
    x, y = squash(a), squash(b)
    if x == y:
        return True
    if abs(len(x) - len(y)) > 1:
        return False
    if len(x) == len(y):
        diff = [i for i in range(len(x)) if x[i] != y[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1 and x[diff[0]] == y[diff[1]] and x[diff[1]] == y[diff[0]])
    short, long = sorted((x, y), key=len)
    return any(long[:i] + long[i + 1:] == short for i in range(len(long)))


def added_requirements(change):
    """(name, version) for every requirement line a pull request adds."""
    out = []
    for line in change.added("requirements.txt") if "requirements.txt" in change.files else []:
        if "==" in line and not line.startswith("#"):
            name, version = line.split("==", 1)
            out.append((name.strip(), version.strip()))
    return out
