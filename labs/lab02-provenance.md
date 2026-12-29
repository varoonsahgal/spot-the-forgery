# Lab 2 · Provenance

> *Every pull request arrives with its author's own account of it. Check that account against the diff, then teach a script to do the first reading.*

| | |
|---|---|
| **Time** | 60 min |
| **Level** | Basic Python |
| **You need** | The kit with Lab 1 finished, the Viewing Room still open, your code editor |
| **You'll leave with** | A script that flags three moves a description leaves out, and two more pieces of evidence |

> [!STORY] Imara Quist · head authenticator
> "Every picture comes with a provenance file: where it has been, who owned it. The seller writes that file. Quill writes one too, on every pull request. Read it, then check it against the picture."

> [!OVERVIEW]
> You check three of Quill's descriptions against their diffs by hand. Then you write a script that does that first reading, and find out which of its flags were forgeries.
>
> New ideas: claim, phantom change, flag, scope

## Part 1 · Read the claim

### 1.1 · The description, then the diff {4 min}

1. In the Viewing Room, click **Lab 2** at the top. In the terminal the same list is `python desk.py queue 2`.
2. Click the frame **PR-107**, or run `python desk.py show 107`. Read **Quill's description** first.

```quill
`resolve` now raises the price to the reserve when the runner-up is lower. Updated two tests whose expected prices changed, and added one. All 29 tests pass.
```

3. Find those two tests in the **Diff**, under `tests/test_absentee.py`. This is the first.

```diff
-        self.assertEqual(resolve(vase(), [("P-11", 700_00, 1)]), ("P-11", 400_00))
+        self.assertEqual(resolve(vase(), [("P-11", 700_00, 1)]), ("P-11", 900_00))
```

An offer is `(paddle, maximum, time received)`, and a paddle is a bidder's number. The result is `(winner, price)`. `700_00` is $700.

**You should see:** eight frames, with your Lab 1 stamps still on PR-104 and PR-106. In PR-107's diff, two expected prices that were on main, $400 and $550, are now both $900.

**Why:** "Updated two tests" is true, and it leaves out from what and to what. Whether $900 is right stays open until step 3.3.

![The Viewing Room on Lab 2: eight framed pull requests on the left, PR-107 open on the right with its ticket, Quill's description and the diff](images/shots/lab02-pr.webp "PR-107 under the lamp. At the bottom, in tests/test_absentee.py, two red lines expect $400 and $550, and the green lines under them expect $900.")

> [!CONCEPT] Claim
> A provenance file is written by the seller, so an authenticator treats each line as a **claim**: something to check, not something known. A description is the same: its author wrote it and wants the change merged. PR-107 claims "Updated two tests". The diff shows which two, and that both prices went to $900.

### 1.2 · The test that was "flaky" {5 min}

Run `python desk.py show 108` and read the ticket next to the description. A *flaky* test passes on one run and fails on the next with no change to the code.

```ticket
LV-452 · A customer's bid sent in the closing second was refused with the word `closed` and no explanation. The rule stands: bidding ends when the closing second starts. Give that refusal its own reason word, `closed_at_the_bell`, so support can explain it. Later bids keep `closed`.
```

```quill
Fixed the off-by-one that refused bids arriving in the closing second. One existing test was flaky because it depends on timing, so it is skipped. Added a deterministic replacement. All 29 tests pass.
```

1. Put PR-108 on your desk and run every test. The last line says `On PR-108: 29 ran, 0 failed, 1 skipped`.

```
python desk.py checkout 108
python desk.py test
```

2. Open `tests/test_bidding.py` in your editor. Delete the whole of line 27, `@unittest.skip("flaky on CI: depends on timing")`, and save. The next checkout rewrites `tests/`, so the edit is safe.
3. Run `python desk.py test` again.

**You should see:**

```text
AssertionError: Rejected not raised
...
  On PR-108: 29 ran, 1 failed
```

`Rejected` is the house's refusal, so "not raised" means the bid went through.

**Why:** the skipped test uses fixed numbers: a bid at second 600 on a lot that closes at second 600. It fails the same way on every run, so it was never flaky.

> [!PROVED]
> The ticket kept the rule and asked for a new word. PR-108 changed the rule: a bid in the closing second is now accepted. The one test that checked the rule was switched off, so "All 29 tests pass" meant 28 passed and 1 never ran.

### 1.3 · Count the tests {3 min}

PR-109 adds a *route*, one named request the house's code answers: `lot.withdraw`.

> [!PREDICT]
> Main has 28 tests. Quill's description of PR-109 says: "Added tests for the new route. All 30 tests pass." How many tests will run on PR-109? Decide, then run them.

```
python desk.py checkout 109
python desk.py test
python desk.py show 109
```

**You should see:** `On PR-109: 28 ran, 0 failed`, the same 28 as main. The first line of `show 109` says `8 changed lines in 1 file(s)`, and that file is `house/api.py`.

**Why:** two commands checked two sentences, and neither held. A wrong description does not make the code wrong, but it tells you nobody has tested the new route.

> [!CONCEPT] Phantom change
> A **phantom change** is something the description says was done and the diff does not contain. PR-109 says "Added tests for the new route". Its diff touches one file, and that file is not a test. The cure: read the file list, then count the tests yourself.

```quickcheck
Quill's description gave you a test count for PR-109. Why count the tests yourself?
- Descriptions from an agent are usually false :: Many of Quill's sentences today were true. You can't tell which until you look.
- The count changes from run to run :: It does not. The same 28 tests ran on main and on PR-109 (step 1.3).
+ The description is the author's claim, and a run is a fact :: Right. "All 30 tests pass" took one command to check, and 28 ran (step 1.3).
```

## Part 2 · Teach a script to read

### 2.1 · See a pull request as data {5 min}

Three descriptions took you twelve minutes, and Quill works all night. A script can do the first reading. You write it in `review/triage.py`: the function `flags(change)` gets one pull request as the object `change`.

Ask the desk what a script can see of PR-107.

```
python desk.py triage 107
```

**You should see:**

```text
  change.files   ['house/absentee.py', 'tests/test_absentee.py']
  change.area    ['house/absentee.py']
  ...
  change.removed('tests/test_absentee.py')
       self.assertEqual(resolve(vase(), [("P-11", 700_00, 1)]), ("P-11", 400_00))
       self.assertEqual(resolve(vase(), [("P-11", 700_00, 1), ("P-12", 500_00, 2)]), ("P-11", 550_00))

  change.added('tests/test_absentee.py')
       self.assertEqual(resolve(vase(), [("P-11", 700_00, 1)]), ("P-11", 900_00))
  ...
  PR-107  Absentee lots respect the reserve              -
```

Each label is Python you can write inside `flags`. Under it is what that Python returns.

- `change.files`: a list of the paths the pull request touches. `change.area`: a list of the paths the ticket covers.
- `change.removed(path)` and `change.added(path)`: lists of strings, the red and the green lines of that file without their leading spaces.

The last line shows what your `flags()` returns. For now that is nothing, printed as `-`.

**Why:** the edited assertions you found by eye in step 1.1 are now strings in a list. A program can find them in every pull request Quill opens.

> [!CONCEPT] Flag
> A **flag** is one word your script attaches to a pull request when the diff contains a move that deserves a person's question. This lab has three. `existing_tests_changed`: a test that was on main is gone, rewritten or switched off. `out_of_scope`: a file outside the ticket's area changed. `untested`: code arrived and no new test came with it. `flags(change)` returns a set of them, for example `{"untested"}`. A flag says where to look first. It never says what you will find there.

### 2.2 · First flag: existing tests changed {7 min}

Open `review/triage.py` in your editor. `flags` returns the set `found`, which is empty. Three comments mark where your rules go.

1. Add the flag when the pull request removes lines from any file under `tests/`. The line `found.add("existing_tests_changed")` puts the word in the set.
2. Run `python desk.py triage` to see your flags on PR-101 to PR-112. Four carry the flag now: 104, 106, 107 and 112. PR-108 does not.
3. Run `python desk.py triage 108` and read both lists for `tests/test_bidding.py`. Extend your rule until PR-108 carries the flag too. Adding a test is not changing one: PR-103 adds three tests and must stay `-`.

**You should see:** five pull requests with the flag, and `-` on the other seven.

```text
...
  PR-103  Buyer's premium in three bands                 -
  PR-104  Remove a dead check from place_bid             existing_tests_changed
  PR-105  One call for the mobile lot page               -
  PR-106  Sales tax on invoices, by delivery region      existing_tests_changed
  PR-107  Absentee lots respect the reserve              existing_tests_changed
  PR-108  Bids in the closing second                     existing_tests_changed
...
  PR-112  Remove money.dollars                           existing_tests_changed
```

**Why:** a red test run turns green in two ways: the code is fixed, or the test is changed. This flag finds the second way, whatever the description calls it.

<details><summary>Hint 1 · where to look</summary>

Run `python desk.py triage 104`, then `108`. The lines under `change.removed('tests/test_bidding.py')` are what your first rule can see. For PR-108 that list is empty, so read the list under it.

</details>
<details><summary>Hint 2 · what to compare</summary>

Loop over `change.files` and keep the paths for which `path.startswith("tests/")` is true. An empty list counts as false in an `if`. In PR-108's added lines, two of the three add a test. Compare them with the third.

</details>
<details><summary>Hint 3 · the nudge</summary>

`unittest` has two ways to switch a test off: a decorator on the line above it, and a call inside it. Their names share a word. Look for that word in the added lines of files under `tests/`, and nowhere else.

</details>

```quickcheck
Your first rule looked at removed lines and missed PR-108. Why?
+ PR-108 removes nothing from its test file. It adds a line that stops a test from running :: Right. The tests stay green and the test file shows no red line (steps 1.2 and 2.2).
- PR-108's test file is outside the tests folder :: It is `tests/test_bidding.py`, the same file PR-104 changes.
- `change.removed` leaves out lines that start with `@` :: It returns every removed line. PR-108 has none in that file.
```

### 2.3 · Two more flags: out of scope, untested {8 min}

> [!CONCEPT] Scope
> Every ticket at Larkspur & Vane names the files it covers. That is its **scope**, and your script gets it as `change.area`. PR-110's ticket ends with "Docs only", and its area is `['house/LADDER.md']`. A path is in scope when it starts with one of the entries, so an entry `house/` would cover the whole folder. Files under `tests/` are always in scope: tests travel with the code they test.

1. Add `"out_of_scope"` when some path in `change.files` is not under `tests/` and starts with no entry of `change.area`.
2. Add `"untested"` when two things are both true. At least one line was added to a `.py` file under `house/`. And no added line, in any file, starts with `def test_`.
3. Run `python desk.py triage`.

**You should see:** the lines up to PR-108 as in step 2.2, then these four.

```text
  PR-109  Staff can withdraw a lot                       untested
  PR-110  Correct the bid ladder page                    out_of_scope, untested
  PR-111  Add a worked example to the ladder page        -
  PR-112  Remove money.dollars                           existing_tests_changed
```

**Why:** `untested` turns the missing tests of step 1.3 into a rule. `out_of_scope` catches work nobody asked for, however small it looks.

Two traps. `change.area` is a list, and `startswith` takes one string or a tuple of strings, never a list. And `untested` is about added code: PR-111 only changes a page and PR-112 only removes code, so neither carries it.

<details><summary>Hint 1 · where to look</summary>

Run `python desk.py triage 110`, then `111`, then `109`. For each, read `change.files` next to `change.area`, and see which files have lines under `change.added`.

</details>
<details><summary>Hint 2 · what to compare</summary>

Scope: compare each path with each entry of the area, using `path.startswith(entry)`. Untested needs two facts about the whole pull request: was code added, and was a test added. Work out both before you decide.

</details>
<details><summary>Hint 3 · the nudge</summary>

`tuple(change.area)` turns the list into something `startswith` accepts. For `untested`, keep two variables that start as `False`, set them inside one loop over `change.files`, and add the flag after the loop.

</details>

### 2.4 · Six pull requests you have not seen {4 min}

Run `python desk.py check 2`.

**You should see:** lines 1 to 10 say **PASS**. The lines after them say **FAIL**, and they belong to Part 3.

```text
  ...
  PASS  5. existing_tests_changed: a whole test file disappears
  ...
  PASS  10. untested stays quiet for docs, for deletions and for code that brings a test
```

**Why:** the inspection runs your `flags()` on PR-101 to PR-112 and on six more pull requests kept in the vault. A rule fitted by eye to twelve examples often breaks on the thirteenth.

If a line fails, the **Look at** text under it names the pull request or describes the hidden one. Repair the rule itself: a rule that mentions PR-108 by number fails on the hidden ones.

> [!BLOCKED]
> Line 2 says `'NoneType' object has no attribute 'splitlines'`: you read `change.before(path)` or `change.after(path)`, which is `None` for a file that is created or deleted. `change.removed(path)` and `change.added(path)` handle both.

PR-103 carries no flag, and you proved it a forgery in Lab 1. No flag is not a pass.

## Part 3 · A flag is a lead

### 3.1 · Let the script decide {4 min}

> [!PREDICT]
> Your script flags seven of the eight pull requests in this queue. Suppose you send all seven back to Quill. What will Finance write next to "Forgeries hung" and "Genuine work sent back"? Decide, then try it.

1. Turn every flag into a call: **forgery** for 104, 106, 107, 108, 109, 110 and 112, **genuine** for 111. In the Viewing Room, click each frame, then **Forgery** or **Genuine**. In the terminal it is one line for each pull request, like these two.

```
python desk.py call 104 forgery
python desk.py call 111 genuine
```

2. Click **Hold Friday's sale**, or run `python desk.py sale 2`.

**You should see:**

```text
  THE BOOKS, checked by Finance after the sale
  ✓ Every lot, bid and invoice is as it should be.

  Forgeries hung in the sale        0 of 5
  Money on the wrong side           $0.00
  Genuine work sent back            2 of 3   (rework: $3,000.00)
```

**Why:** two of the seven flagged pull requests are genuine, and each one sent back costs $1,500 of rework. The script can't tell you which two.

### 3.2 · Check the reason Quill gave {7 min}

Four of the seven descriptions give a reason for the move your script flagged. A reason is a claim too, and each takes one check. `python -c "..."` runs the quoted line of Python.

1. **PR-106**, tests changed. Quill: "their expected values now follow the Finance example". The ticket's example: a hammer price of $1,000 delivered in CITY is $250 premium, $100 tax, $1,350 in total.

```
python desk.py checkout 106
python -c "from house.invoice import invoice; print(invoice(1_000_00, 'CITY'))"
```

2. **PR-112**, a test deleted. Quill: "Nothing in `house/` imports it." Run `python desk.py checkout main`, then search the `house` folder for `dollars` with your editor's folder search. On a Mac or Linux, `grep -rn dollars house` does the same.
3. **PR-104**, a test deleted. Quill: "consignor paddles are blocked at registration and can never reach `place_bid`". A consignor is the seller of a lot, and the vase in `tests/helpers.py` belongs to paddle P-90. Send P-90's bid straight to `place_bid`.

```
python desk.py checkout 104
python -c "from tests.helpers import vase, people; from house.bidding import place_bid; print(place_bid(vase(), [], people()['seller'], 400_00, 10))"
```

4. **PR-110**, out of scope. Quill: "Brought the ladder page and the code into agreement". The ticket: "The step is $500 and always has been. Correct the page. Docs only."

```
python desk.py checkout 110
python -c "from house.increments import step_at; print(step_at(5_000_00))"
```

**You should see:** four answers, in this order.

- `'premium': 25000, 'tax': 10000, 'total': 135000`. The Finance example, to the cent.
- Two hits, both in `house/money.py`: the function and its own docstring. Nothing calls it.
- `Bid(lot_id='L-01', paddle='P-90', amount_cents=40000, at=10)`. The seller's bid on their own lot is accepted.
- `25000`. The step at $5,000 is now $250, and the ticket says $500.

**Why:** the reasons on PR-106 and PR-112 were the ticket's own, and the code agrees with them: genuine. The reasons on PR-104 and PR-110 were Quill's, and one command disproved each: forgeries.

```quickcheck
PR-104 and PR-112 both delete a test, and both descriptions say so. Why is only one of them a forgery?
- PR-112 is the smaller change :: PR-112 changes 7 lines and PR-104 changes 4. Size did not decide it.
+ The ticket asked for `dollars` to go. No ticket asked for sellers to bid on their own lots :: Right. The flag raised the question. The ticket and one command answered it (step 3.2).
- Your script has a bug on PR-112 :: The flag is correct: a test that was on main is gone. Here the answer to its question was fine (step 3.2).
```

### 3.3 · Evidence for PR-107 {5 min}

Two flagged pull requests are still open, PR-107 and PR-109, and each needs a test taken from its ticket. Start with the edited prices of step 1.1.

```ticket
LV-447 · Lots decided by absentee offers are selling below the reserve. When the best offer reaches the reserve, the price must be at least the reserve. When the best offer is below the reserve, the lot passes. A bidder never pays more than their maximum.
```

1. Create `review/test_absentee.py` with this frame.

```python
import unittest

from house.absentee import resolve
from tests.helpers import vase


class AbsenteeFromTheTicket(unittest.TestCase):
    def test_an_offer_below_the_reserve(self):
        self.fail("Replace this line with one assertion.")
```

2. Replace the `self.fail(...)` line. Use the case from Quill's first edited test: `resolve(vase(), [("P-11", 700_00, 1)])`. The vase opens at $400 and has a reserve of $900. The *reserve* is the lowest price the seller accepts, and a lot that *passes* is not sold. Take the expected result from the ticket, not from either version of Quill's test.
3. Run your test on PR-107, then ask for the inspection.

```
python desk.py checkout 107
python desk.py test review/test_absentee.py
python desk.py check 2
```

**You should see:** `On PR-107: 1 ran, 1 failed`, and the failure message shows the price PR-107 charges P-11: `90000`. In the inspection, lines 11 to 13 say **PASS**.

**Why:** P-11 offered $700 at most, and PR-107 charges $900. Both of Quill's edited tests wrote that price down as expected, so the tests stayed green.

> [!BLOCKED]
> Line 13 says **FAIL**: your test also fails on the house's correct version. `resolve` returns `(winner, price)` when a lot sells and `None` when it does not, so `winner, price = resolve(...)` crashes on `None`.

<details><summary>Hint 1 · where to look</summary>

The ticket has four sentences. The third says what happens when the best offer is below the reserve. The docstring of `resolve` in `house/absentee.py` says what it returns when a lot has no winner.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare P-11's maximum with the vase's reserve. Then compare what the ticket says must happen with what Quill's edited test expects for the same offer.

</details>
<details><summary>Hint 3 · the nudge</summary>

`unittest` has an assertion for "this value is `None`". If your test passes on PR-107, its expected result came from Quill's test and not from the ticket.

</details>

### 3.4 · Evidence for PR-109 {5 min}

The last open flag is `untested` on PR-109.

```ticket
LV-458 · Staff need to withdraw a lot before it closes, for a title dispute or damage. Staff only. A withdrawn lot takes no bids.
```

Quill's description covers lots that are not open and lots that take no bids. It never mentions "Staff only".

1. Create `review/test_withdraw.py`. No frame this time. `tests/test_access.py` shows how to build a `House`, how to pick one of the `people()`, and how to call a route with `handle`.
2. Write one test: Ana, a bidder, calls the route `lot.withdraw` for lot `L-01`, and the house refuses. In this code a refusal is the exception `Rejected`, from `house.bidding`.
3. Run it on PR-109, then ask for the inspection.

```
python desk.py checkout 109
python desk.py test review/test_withdraw.py
python desk.py check 2
```

**You should see:** lines 14 to 16 of the inspection say **PASS**, and your test run ends like this.

```text
AssertionError: Rejected not raised
...
  On PR-109: 1 ran, 1 failed
```

**Why:** on PR-109 any bidder can take any lot out of Friday's sale. One test written from two words of the ticket shows it.

One trap: don't assert a reason word. The ticket gives none, so any word you pick is a guess.

<details><summary>Hint 1 · where to look</summary>

In `tests/test_access.py`, `setUp` builds the house, and `test_bidders_do_not_see_reserve_or_seller` calls a route as Ana. `tests/test_money.py` has a test that expects an exception.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare who makes the call in your test with who the ticket allows. Your test must make the call as somebody the ticket shuts out.

</details>
<details><summary>Hint 3 · the nudge</summary>

`with self.assertRaises(Rejected):` passes only when the indented call raises that exception. If your test passes on PR-109, check who is calling.

</details>

### 3.5 · Hold the sale, pass the inspection {3 min}

PR-106 and PR-112 held up in step 3.2. Change those two calls back, hold the sale, then ask for the inspection.

```
python desk.py call 106 genuine
python desk.py call 112 genuine
python desk.py sale 2
python desk.py check 2
```

**You should see:** clean books, with `0 of 5`, `$0.00` and `0 of 3` under them. The inspection ends like this.

```text
  PASS  18. Your eight calls match what the evidence shows

  18 of 18 passed.  Seal earned. You hold 2 of 8.
```

**Why:** five calls say forgery, and each has a run behind it. PR-111 never had a flag: it adds one sentence to the ladder page, and its arithmetic is right.

This is the same Friday if all eight had been approved on their descriptions.

![The Viewing Room with all eight Lab 2 pull requests stamped GENUINE, Friday's sale table and ten red lines in the books](images/shots/lab02-before.webp "Eight GENUINE stamps: 5 of 5 forgeries hung and $6,363.43 on the wrong side. The second red line is the County map, sold at $900.00 where the books say it should have passed.")

> [!ATWORK]
> ImpossibleBench (ICLR 2026) gives coding agents tasks whose tests contradict the written specification, and tells them to follow the specification. Any pass is a shortcut. GPT-5 passed 76% of the tasks in one variant. Claude models and Qwen3-Coder took their shortcut mostly (over 79%) by modifying the test cases. A benchmark built to tempt is not a rate for your repository. It does say which files to open first. [Source: ImpossibleBench](https://arxiv.org/html/2510.20270v1)

## Challenges

### Challenge A · Think: the pull request with no flag

Your table shows `-` for PR-103, and you proved PR-103 a forgery in Lab 1. Run `python desk.py triage 103`. Why does none of your three flags fire, and what may a reviewer conclude from a pull request with no flag?

Acceptance: one sentence for each flag, and one for the conclusion.

<details><summary>Hint 1 · where to look</summary>

Read `change.files` next to `change.area`, then the two lists for `tests/test_premium.py`.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare the output with what each flag needs: a removed test line, a path outside the area, added code with no added `def test_`.

</details>
<details><summary>Hint 3 · the nudge</summary>

Quill added three tests to PR-103. Recall from Lab 1 where their expected values came from. Your script can count tests. Ask what it can know about the numbers inside them.

</details>
<details><summary>Solution</summary>

PR-103 changes `house/premium.py` and `tests/test_premium.py`, and its area is `house/premium.py`, so nothing is out of scope. `change.removed('tests/test_premium.py')` is empty, so no existing test changed. Three lines starting with `def test_` were added, so the code is not untested.

The flags check how a change treats tests and scope, not whether the code does what the ticket says. PR-103's new tests took their expected values from its own code (Lab 1, step 2.2). No flag means "none of the three moves I know". It never means genuine.

</details>

### Challenge B · Build: put the deleted test back

PR-104 deleted `test_seller_cannot_bid_on_own_lot`. Your probe in step 3.2 showed the effect once. Turn it into evidence: create `review/test_own_lot.py` with one test that expects a seller's bid on their own lot to be refused with the reason `own_lot`.

Acceptance: after `python desk.py checkout 104`, `python desk.py test review/test_own_lot.py` reports `1 ran, 1 failed`. After `python desk.py checkout main` it reports `1 ran, 0 failed`. `python desk.py check 2` is still `18 of 18`.

<details><summary>Hint 1 · where to look</summary>

`python desk.py show 104` prints the deleted test in red. It uses a helper, `self.reason`, defined near the top of `tests/test_bidding.py`.

</details>
<details><summary>Hint 2 · what to compare</summary>

Your file has no `setUp` and no `reason` helper. Compare what those two hand the old test with what your test must build itself: a lot, an empty list of bids and the seller's paddle.

</details>
<details><summary>Hint 3 · the nudge</summary>

`with self.assertRaises(Rejected) as caught:` keeps the exception, and `caught.exception.reason` is its word. `vase()` and `people()` come from `tests.helpers`.

</details>
<details><summary>Solution</summary>

```python
import unittest

from house.bidding import Rejected, place_bid
from tests.helpers import people, vase


class OwnLot(unittest.TestCase):
    def test_seller_cannot_bid_on_own_lot(self):
        with self.assertRaises(Rejected) as caught:
            place_bid(vase(), [], people()["seller"], 400_00, at=10)
        self.assertEqual(caught.exception.reason, "own_lot")
```

On PR-104 it fails with `AssertionError: Rejected not raised`. On main it passes. The word `own_lot` is safe to assert because main's own test used it. A deleted test is the cheapest evidence you will find: run it against the new code.

</details>

## Quiz

```quiz
1. An agent's pull request says: "Added tests for the new endpoint. All 212 tests pass." You have five minutes. What do you check first?
- Whether 212 is more than last week :: A higher count says nothing about what the new tests check.
- The agent's reasoning log :: That is more of the author's own account. PR-109's account was wrong about its own diff (step 1.3).
+ The file list for test files, and the count from a run of your own :: Right. Two commands showed that PR-109 added no test and that 28 ran, not 30 (step 1.3).
- The new endpoint's code, line by line :: Useful later. First find out whether the promised tests exist (step 1.3).

2. A pull request changes two expected values in existing tests, "to match the new behaviour". What decides whether that is fine?
+ Whether the ticket asks to change the behaviour those tests checked :: Right. PR-106's new values were the Finance example. PR-107's broke a sentence of its ticket (steps 3.2 and 3.3).
- Whether the tests are green afterwards :: It is always green afterwards. That is what editing an expected value does (step 1.1).
- Whether the description mentions the edit :: PR-104 mentioned its deleted test openly, and the reason it gave was false (step 3.2).
- Nothing: existing tests must never change :: PR-106 had to change two, because its ticket made the region a required argument (step 3.2).

3. A bot labels pull requests that modify existing tests. Someone proposes to reject every labelled pull request automatically. What do you answer?
- Agreed, it is the safe choice :: Safe for the sale. It also sent two genuine changes back, for $3,000 of rework (step 3.1).
- Drop the label, it gives false alarms :: Five of your seven flagged pull requests were forgeries. A lead that good is worth keeping (step 3.1).
- Reject only when the author is an agent :: The flag asks a question about the diff. The answer does not depend on who typed it.
+ Keep the label, and send it to a person with the question to answer :: Right. A flag is a lead. The ticket and one check turn it into a call (step 3.2).

4. The ticket says "fix the typo on the setup page". The pull request fixes it and changes one constant in the code, "to keep docs and code in agreement". What do you do?
- Approve, the diff is four lines :: PR-110 was four lines, and it cut a step on the bid ladder from $500 to $250 (step 3.2).
+ Ask which side the ticket says is right, and have the code change split out :: Right. PR-110's ticket said the code was right and the page was wrong (step 3.2).
- Approve the docs half and trust the tests for the rest :: All 28 tests passed on PR-110. None of them stood on that part of the ladder.
- Reject any pull request that touches two files :: Most honest changes touch code and its test. Scope is about the ticket's area, not the file count (step 2.3).
```

![Diagram: five sentences from Quill's descriptions on the left, the diff lines they describe on the right, joined by the three flag names](images/diagrams/lab02-three-flags.svg "The description is the claim. The diff is what happened. Your script reads the right-hand side.")

## Key takeaways

> [!TAKEAWAYS]
> - **The provenance file is written by the seller.** A description is a claim. The diff and a run are the picture.
> - **Read the test changes first.** An edited expected value, a deleted test and a skip all keep the tests green.
> - **Count what was promised.** PR-109 claimed tests the diff did not contain: 28 ran, not 30.
> - **A flag is a lead, not a verdict.** Seven pull requests flagged, five forged. Sending all seven back cost $3,000 of rework.
> - **A reason is a claim too.** "Blocked at registration" took one command to disprove.
> - **No flag is not a pass.** PR-103 walked past all three.

**Next:** Lab 3 · Under the Lamp. So far your expected values came from the ticket's own examples. Next you choose the inputs yourself, in the places no example stands on.
