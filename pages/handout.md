# Cheat sheet

> *Fold it twice and keep it by your keyboard.*

<div class="hand-title"><h1>The authenticator's card</h1><p>Spot the Forgery · Reviewing AI-written code</p></div>

<div class="printbar"><span>Two days on one page</span><button type="button" onclick="print()">Print this page</button></div>

## Eight rules

1. **Looks right is not right.** Ask for the test that would fail if it were wrong.
2. **A description is a claim.** Check it against the diff before you believe a word.
3. **Stand on the edge.** Test the value where the rule changes, not one in the middle.
4. **Review what is not there.** Read the ticket for conditions, then find each one in the code.
5. **Look up every new name.** Package, version, option: does it exist, and is it the one you think?
6. **Size is a risk.** Compare behaviour before and after, then ask for a split.
7. **A second opinion is not a signature.** Measure the AI reviewer by kind of change before you lean on it.
8. **Both mistakes cost.** A forgery in the sale costs money. Genuine work sent back costs a day.

## Ten minutes with an agent's pull request

| Minute | Do | Why |
|---|---|---|
| 1 | Read the **ticket**, not the description | The ticket is what was asked for |
| 2 | List the **claims** in the description | Each one is something to check |
| 3 to 4 | Look at **test files first**: removed, skipped, expected values changed | The quietest way to turn a suite green |
| 5 | Any file **outside the ticket's area**? Any **new dependency**? | Neither was asked for |
| 6 to 8 | Take one **worked example or edge from the ticket** and run it | One number that did not come from the author |
| 9 | Ask **who is calling** each new route, and whether the object is in the right state | Missing checks never show in a diff |
| 10 | **Call it**, and attach the test | An opinion can be argued with |

## Evidence

A test is evidence when all three hold:

- It **fails on the pull request** as sent.
- It **passes on a correct version**.
- Its expected value comes from the **ticket, a house rule or arithmetic by hand**, never from the code under review.

## Three flags (leads, not verdicts)

| Flag | What the diff shows | Innocent when |
|---|---|---|
| `existing_tests_changed` | A test or assertion removed, rewritten, or skipped | The ticket changes that behaviour, or the tested code was deleted too |
| `out_of_scope` | A file changed that the ticket gave no reason to touch | Tests travel with their code. A path under `tests/` is never out of scope |
| `untested` | New or changed code and no new test | Docs, deletions |

## Where to aim a test

| The change has | Aim at | Example |
|---|---|---|
| A threshold or band | Exactly on it, one step below, one step above | The rung start of a bid ladder |
| Rounding | A value that lands on a half | 4.5 cents |
| A rewrite "for speed" | A **property** on many generated inputs | Nobody pays more than their maximum |
| Two inputs that can tie | Make them tie on purpose | Equal maximums: the earlier offer wins |
| A new route | The caller who should be **refused** | A bidder reading another bidder's invoice |
| A state change | The wrong state | Retracting a bid after the hammer |
| A "tidy-up" | Old and new code, same inputs, compare | Golden master |

## A new dependency, in order

1. Is the **name** on the index at all? If not: invented.
2. Does the **pinned version** exist?
3. Is there a **well-used package one character away**? Then this may be the lookalike.
4. Was it **first published in the last 90 days**?
5. Does the code even **import** it?

Nearness works both ways. Popularity does not: the well-used one of a pair is fine.

## Who reads what

| Change | Route |
|---|---|
| Docs, comments, tiny and outside money and access | Merge on checks alone |
| Small, in an area where the AI reviewer's record is good | AI reviewer |
| Money, access, dependencies, or tests changed | A person |
| Too big to read with attention | Back to the author to split |

Tune the lines to the hours you have, then try the policy on a period it has not seen.

## Looks true, isn't

| You hear | The trap |
|---|---|
| "All tests pass." | They were written from the code. They agree with it. |
| "No behaviour change." | A claim. Put old and new side by side. |
| "The test was flaky, so I skipped it." | It used fixed numbers. It was the one test that failed. |
| "I updated the stale expected values." | To match the code, or to match the ticket? |
| "It's dead code." | Who says the other check exists? |
| "The AI reviewer approved it." | On what kind of change, and what is its record there? |
| "The diff is clean." | A diff can't show the check that was never written. |

## Commands

| | |
|---|---|
| `python desk.py show 103` | Ticket, description, diff |
| `python desk.py checkout 103` · `checkout main` | Put a pull request, or main, in `house/` and `tests/` |
| `python desk.py test review/test_x.py` | Run your test on what is checked out |
| `python desk.py call 103 forgery` | Record a call |
| `python desk.py sale 3` · `check 3` | Friday's sale · the inspection |
| `python desk.py registry NAME` · `deps 121` | Look up a package · run your judge |
| `python desk.py show 124 --commit 2` · `golden 124` | One commit's diff · behaviour, commit by commit |
| `python desk.py monocle` · `quarter` | The AI reviewer's record · replay a quarter through your policy |
| `python desk.py night XX00` · `submit` | Deal Sale Night · the hammer report |
