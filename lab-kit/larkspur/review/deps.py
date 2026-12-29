"""Lab 5. A verdict on one pinned requirement, from the house's package index.

registry["snapshot"]                    the day the index was copied, "2026-12-01"
registry["packages"][name]              first_published, weekly_downloads, maintainers, licence, versions
vault.names.near(a, b)                  True when two different names are easy to confuse
"""
from vault.names import near  # noqa: F401


def judge(name, version, registry):
    """Return one word: unknown_package, unknown_version, lookalike, too_new or ok."""
    return "ok"
