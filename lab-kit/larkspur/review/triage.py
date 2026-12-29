"""Lab 2. Flags for one pull request, worked out from its diff. A flag is a question for a person, not a verdict.

`change` gives you:
    change.files            paths the pull request touches, for example "tests/test_bidding.py"
    change.area             path prefixes the ticket covers, for example ["house/bidding.py"]
    change.removed(path)    lines taken out of that file, stripped of leading spaces
    change.added(path)      lines put into that file, stripped of leading spaces
    change.before(path)     the whole file on main, or None if the pull request creates it
    change.after(path)      the whole file after the pull request, or None if it deletes it
"""


def flags(change):
    found = set()
    # existing_tests_changed: a test or an assertion that was on main is gone, rewritten or switched off
    # out_of_scope: the pull request changes a file outside the ticket's area
    # untested: code is added under house/ and no new test arrives with it
    return found
