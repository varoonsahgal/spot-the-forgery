"""Lab 7. The review policy: which pull request gets which kind of review.

`pr` is a dict with what is known before the merge:
    pr["lines"]     changed lines
    pr["areas"]     parts of the code it touches: access, bidding, catalogue, deps, docs, money, ui
    pr["flags"]     what your Lab 2 triage would raise: existing_tests_changed, out_of_scope, untested
    pr["monocle"]   "flagged" or "clean"
    pr["author"]    "Quill" or a person's name
    pr["id"]        its number in the quarter, such as Q3-014

Return one word:
    "merge"     nobody looks
    "monocle"   merge if Monocle is clean. If Monocle flags it, a person reviews it
    "human"     a person reviews it
    "split"     send it back to be split, then a person reviews the pieces
"""


def route(pr):
    return "human"
