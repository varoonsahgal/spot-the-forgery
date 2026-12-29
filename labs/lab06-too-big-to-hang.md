# Lab 6 · Too Big to Hang

> *One tidy-up, seven commits, nine files, and a promise that nothing changed. Stop reading, and make the old code and the new code answer the same questions.*

| | |
|---|---|
| **Time** | 60 min |
| **Level** | Basic Python |
| **You need** | The kit with Lab 5 finished, or `python desk.py catchup 6 WORD` with your instructor's word |
| **You'll leave with** | A harness that names the commits where behaviour changed, and a split you can defend |

> [!STORY] Tavish Brennan · engineering manager
> "It's a tidy-up. Seven commits. The ticket says 'no behaviour change' and so does Quill. I want it merged before lunch. You don't have to prove anything this time. There's nothing in it to prove."

> [!OVERVIEW]
> You try to read one large pull request, then stop reading. You put the same sales through the code before and after each commit, and read only where the answers differ. Then you send the pull request back in pieces.
>
> New ideas: size as risk, golden master, noise, split

## Part 1 · Try to read it

### 1.1 · Read all of it {6 min}

1. Open this lab's queue. It holds one pull request.

```
python desk.py queue 6
```

2. In the Viewing Room, click the **Lab 6** tab, then the frame **PR-124**. If the Viewing Room is closed, run `python desk.py start` in a terminal of its own. The terminal shows the same text:

```
python desk.py show 124
```

3. Set a timer for four minutes. Read the **Ticket**, **Quill's description** and the **Commits**, then as much of the **Diff** as the time allows. Run nothing. A **commit** is one saved step inside a pull request, with its own title and its own diff.

```ticket
LV-512 · Tidy the bidding and money code before Geneva: clearer names, shared helpers, type hints, docstrings. No behaviour change. Also add `reserve_met` to `lot.get`, so the website can show 'Reserve met'.
```

```quill
Seven commits: clearer names, one shared helper, type hints, docstrings, and a reformat of three small modules. No behaviour change apart from the new `reserve_met` field on `lot.get`. Added one test. All 29 tests pass.
```

**You should see:** the heading says `60 changed lines in 9 file(s)`. Under **COMMITS** there are seven titles, from `Rename a local in place_bid` to `Docstrings for public functions`.

**Why:** this is the review Tavish asked for: one read-through before lunch. Notice how closely you read the first file, and how closely the ninth.

> [!PREDICT]
> The ticket orders one change in behaviour: the new `reserve_met` field. In how many of the seven commits does the code start to behave differently? Pick a number before you go on.

![The Viewing Room with PR-124 open: ticket LV-512, Quill's description, a numbered list of seven commits, the Genuine and Forgery buttons, and the first three files of the diff](images/shots/lab06-pr.webp "PR-124 before any call: 60 lines, 9 files, seven commits. The screen ends in the third file, with six more below it.")

> [!CONCEPT] Size as risk
> A big pull request is a risk even when every line in it is easy. A reader's attention runs out before the diff does. PR-124 has only 60 changed lines, but they sit in 9 files and do seven different jobs. A rename, a type hint and a rule about money all get the same glance. Count three things: lines, files and purposes. The higher each count, the easier it is for the one line that matters to pass unread.

### 1.2 · Read one commit, run Quill's tests {5 min}

1. Show the first commit alone.

```
python desk.py show 124 --commit 1
```

2. Put the whole pull request on your desk, run every test, then put main back.

```
python desk.py checkout 124
python desk.py test
python desk.py checkout main
```

**You should see:** commit 1 is `4 changed lines in 1 file(s)`, and the test run ends with `On PR-124: 29 ran, 0 failed`.

```diff
-    least = min_next_bid(bids[-1].amount_cents) if bids else lot.start_cents
-    if amount_cents < least:
+    minimum_bid = min_next_bid(bids[-1].amount_cents) if bids else lot.start_cents
+    if amount_cents < minimum_bid:
```

**Why:** in a rename, any line that is not the rename stands out, so one commit takes seconds to judge. Quill's "All 29 tests pass" is true: the code agrees with the tests that came with it.

```quickcheck
Commit 1 took seconds to judge. The whole of PR-124 took four minutes and left you unsure. Why the difference?
- The whole diff contains harder Python :: The hardest line in PR-124 is a dict comprehension. Difficulty is not what wore your attention out (step 1.1).
+ One commit has one purpose, so you know what a wrong line would look like :: Right. Across nine files and seven purposes nothing stands out, and every line gets the same glance (steps 1.1 and 1.2).
- `--commit` leaves out the risky lines :: It shows every line of that commit. The seven commits together are the whole diff (step 1.2).
```

## Part 2 · Golden master

### 2.1 · Run the harness as it ships {5 min}

1. Open `review/golden.py` in your editor. A **harness** is a program that runs other code and records its answers. This file tells the harness what to run. Read its two functions and change nothing yet.
   - `cases(rng)` chooses the inputs: 200 pairs of a reserve (the lowest price the seller accepts) and a top bid. Each `yield` hands one case to the harness. `rng` is a seeded random generator, as in your Lab 3 property tests, so every run draws the same 200.
   - `probe(case)` puts one case through the house code: it creates one lot, places one bid and closes the lot. It returns the lot's status and the winner's invoice.
2. Run the harness against PR-124.

```
python desk.py golden 124
```

**You should see:**

```text
  PR-124, commit by commit, through review/golden.py (200 cases)

  #  commit                                               lines  behaviour
  1  Rename a local in place_bid                              4  same
  2  Extract a reserve_met helper                             5  same
  3  Type hints for the ladder, money and premium            14  same
  4  lot.get tells the website when the reserve is met       10  same
  5  Reformat invoice, access and absentee                   19  same
  6  Simplify percent                                         2  same
  7  Docstrings for public functions                          6  same
```

**Why:** the command ran your 200 cases eight times: on main, then on main plus one commit, plus two, up to all seven. `same` means that not one of the 200 answers moved when that commit went in.

> [!CONCEPT] Golden master
> A **golden master**, also called a characterisation test, has no expected values. It puts the same inputs through the code before a change and after it, and reports every input whose output differs. Think of photographing a picture before and after cleaning, then laying one photo over the other. It can't say the old behaviour was right. It can say whether "no behaviour change" is true. `cases` decides which sales are photographed, and `probe` decides how much of each is in the frame.

![Diagram: the same inputs from a fixed seed go through the code before the commit and the code after it, and the two sets of outputs are compared](images/diagrams/lab06-golden.svg "Same inputs, two versions of the code, compare the outputs. No expected values are needed.")

Seven times `same`, and 29 green tests on top. This is the table Tavish hoped for.

### 2.2 · Check what the 200 cases were {4 min}

1. Ask the harness what it tried. Keep this command: you will want it again.

```
python desk.py golden 124 --cases
```

2. Read the two lines inside the loop of `cases`. `rng.randrange(1, 50)` is a whole number from 1 to 49.

```python
        reserve = rng.randrange(1, 50) * 1_000_00            # a whole number of thousands
        top_bid = reserve + rng.randrange(1, 20) * 500_00    # comfortably above the reserve
```

3. From those two lines, count three kinds of case: the lot fails to sell, the bid equals the reserve, an amount has cents.

**You should see:** the number of cases, the first three, and what `probe` returns for the first. Every amount is in cents and ends in at least four zeros, and the first lot sold. All three counts are zero.

```text
  review/golden.py on main: 200 cases

  the first three cases
    {'reserve': 800000, 'top_bid': 1350000}
    {'reserve': 3300000, 'top_bid': 4150000}
    {'reserve': 4200000, 'top_bid': 4400000}
  what probe() returns for the first one
    {'status': 'sold', 'invoice': {'hammer': 1350000, 'premium': 337500, 'total': 1687500, 'due': 1687500}}
```

**Why:** a golden master sees a change only when one of its inputs walks through the changed line and comes out different. These 200 cases are one sale, held 200 times: a round bid, far above a round reserve.

### 2.3 · Stand on the reserve {9 min}

Change `cases` so that it also tries lots that fail to sell and lots that only just sell. In Lab 3 you stood on the rung starts of the bid ladder. The reserve is the same kind of line.

Your new `cases` must:

- try three top bids for each reserve: just under it, exactly on it, just over it;
- yield at least 100 cases, each a dict with the keys `reserve` and `top_bid`, the two names `probe` reads;
- take every random number from `rng`.

Two traps:

- A random bid near the reserve almost never lands on it. Put a case there on purpose.
- `import random` with `random.randrange(...)` gives main and each commit different cases. Every row then reads `CHANGED`.

> [!PREDICT]
> Seven rows read `same`. With a bid on each side of the reserve and one on it, how many rows will change: none, one, or more? Decide, then run it.

```
python desk.py golden 124
```

**You should see:** one row has changed, and under it the first case whose answers differ. Your amounts depend on your cases.

```text
  1  Rename a local in place_bid                              4  same
  2  Extract a reserve_met helper                             5  CHANGED in 200 cases
       first: {'reserve': 800000, 'top_bid': 800000}
       before {'status': 'sold', 'invoice': {'hammer': 800000, 'premium': 200000, 'total': 1000000, 'due': 1000000}}
       after  {'status': 'passed', 'invoice': None}
  3  Type hints for the ladder, money and premium            14  same
```

**Why:** `before` is the code up to commit 1 and `after` adds commit 2. A bid of $8,000 on a reserve of $8,000 sold the lot before, and leaves it unsold (`passed`) after.

If all seven rows still read `same`, look under the table. A red `Careful:` line means `probe` raised an error. The harness records the error as the answer, before and after alike, so nothing differs. `python desk.py golden 124 --cases` shows the error next to your first case.

If a second row changed as well, your amounts already have cents: read step 2.4 and move on.

<details><summary>Hint 1 · where to look</summary>

Only the line that sets `top_bid` has to go. A function may `yield` more than once in each turn of its loop.

</details>
<details><summary>Hint 2 · what to compare</summary>

Three bids for each reserve. Compare each with the reserve: one is lower, one is equal, one is higher. Amounts are whole cents, so "just under" has an exact meaning.

</details>
<details><summary>Hint 3 · the nudge</summary>

Put a second `for` loop inside the first. It walks over a tuple of three bids, each written in terms of `reserve`, and the `yield` moves inside it.

</details>

### 2.4 · Give the money some cents {5 min}

One commit found is not six commits cleared. Run `python desk.py golden 124 --cases` again and look at the amounts. With whole-thousand reserves and bids one cent either side, every bid that sells ends in `00` or `01` cents. That is two endings out of a hundred.

1. Change `cases` so that the reserve can be any amount, cents included. Keep the three bids around it.
2. Run `python desk.py golden 124`.

**You should see:** a second row has changed, by one cent.

```text
  6  Simplify percent                                         2  CHANGED in 92 cases
       first: {'reserve': 999350, 'top_bid': 999351}
       before {'status': 'sold', 'invoice': {'hammer': 999351, 'premium': 249838, 'total': 1249189, 'due': 1249189}}
       after  {'status': 'sold', 'invoice': {'hammer': 999351, 'premium': 249837, 'total': 1249188, 'due': 1249188}}
```

**Why:** the premium on a hammer price of $9,993.51 dropped by a cent. Round thousands could never show it: the premium is 25%, and a quarter of a whole dollar is a whole number of cents.

<details><summary>Hint 1 · where to look</summary>

The line that sets `reserve` multiplies by `1_000_00`. The round thousands come from there.

</details>
<details><summary>Hint 2 · what to compare</summary>

`rng.randrange(a, b)` returns a whole number from `a` up to `b`, not including `b`. The starter's range counts thousands of dollars. Compare it with a range that counts cents.

</details>
<details><summary>Hint 3 · the nudge</summary>

`1_00` is one dollar in cents. Ask for a number between one dollar and some tens of thousands of dollars. Multiply by nothing.

</details>

> [!PROVED]
> A bid aimed at the reserve found commit 2, and varied cents found commit 6. Neither kind finds both: random amounts with cents and no bid on the reserve flag commit 6 and leave commit 2 reading `same`.

```quickcheck
The starter harness tried 200 cases and said `same` seven times. Why was that no evidence that PR-124 changes nothing?
- 200 cases are too few :: The starter with 2,000 cases still says `same` seven times. Your 600 found both commits because of where they stand (step 2.3).
- A golden master can't see rounding :: Yours saw one cent on $9,993.51 once the amounts had cents (step 2.4).
+ All 200 cases were the same kind of sale :: Right. A golden master sees a change only if an input walks through it. No starter case stood on the reserve or had cents (step 2.2).
```

### 2.5 · Look where the bidder looks {8 min}

`probe` returns two facts, the status and the invoice. The harness is blind to everything else. A bidder also looks at the website, and the website asks the route `lot.get`.

Make `probe` also return what a bidder is shown about the reserve.

- Import `House` and `handle` from `house.api`, and build a `House(lots, paddles)` that holds your one lot. Both arguments are lists.
- Place the bid through the house: `handle(house, paddle, "bid.place", ...)` takes `lot_id`, `amount_cents` and `at`.
- Ask `handle(house, another_paddle, "lot.get", lot_id=...)`. Add one key to the dict you return: the value of `reserve_met` in that answer.
- Close the lot with the bids the house holds, `house.bids["L-99"]`.

Three traps:

- On main, `lot.get` has no `reserve_met` yet, and square brackets raise `KeyError` there. The harness records `raised KeyError` up to commit 3, row 2 reads `same` again, and a red `Careful:` line appears under the table. `.get("reserve_met")` returns `None` for a missing key.
- Return plain values only: numbers, text, `True`, `False`, `None`, and dicts or lists of those.
- If rows 2 and 6 read `same` again, run `python desk.py golden 124 --cases`. Either `probe` raises an error, or you close the lot with an empty list of your own and it never sells.

Run `python desk.py golden 124`.

**You should see:** rows 2 and 6 as before, and a third changed row, in every case you have.

```text
  4  lot.get tells the website when the reserve is met       10  CHANGED in 600 cases
       first: {'reserve': 999350, 'top_bid': 999349}
       before {'reserve_met': None, 'status': 'passed', 'invoice': None}
       after  {'reserve_met': False, 'status': 'passed', 'invoice': None}
```

**Why:** commit 4 changes all 600 answers, and it is the one change the ticket ordered. A golden master reports differences, and only the ticket says which of them were asked for.

> [!CONCEPT] Noise
> **Noise** is a difference the harness reports although the code did not change. It comes from anything in the output that varies between two runs of the same code: the clock, an unseeded random number, an object's memory address. The text form of your house is `<house.api.House object at 0x1077e9ad0>`, with a new address on every run. Return `house` itself from `probe`, and all seven commits of PR-124 read `CHANGED`, renames and docstrings included. A harness that flags a docstring teaches the team to ignore the harness.

<details><summary>Hint 1 · where to look</summary>

`House` and `handle` live in `house/api.py`. Your `review/test_detail.py` from Lab 4 builds a house and calls a route as a bidder. Quill's new test, in the diff of commit 4, makes both calls you need.

</details>
<details><summary>Hint 2 · what to compare</summary>

The starter places its bid with `place_bid` and a list of its own. Compare that with what the website can see: `lot.get` only knows the bids in `house.bids`.

</details>
<details><summary>Hint 3 · the nudge</summary>

Three lines replace two, between creating the lot and closing it. First a house with your lot in a list. Then a `bid.place` call as the bidding paddle. Then a `lot.get` call as a second paddle, with its answer kept in a variable.

</details>

## Part 3 · Split it

### 3.1 · Read two diffs, not nine files {6 min}

Your harness named three commits, or two if you skipped step 2.5. The ticket ordered commit 4, which leaves two to read.

```
python desk.py show 124 --commit 2
python desk.py show 124 --commit 6
```

In each diff, find the one line that explains your table. The `before` and `after` lines from steps 2.3 and 2.4 are the question each diff has to answer.

**You should see:** `5 changed lines in 1 file(s)` for commit 2 and `2 changed lines in 1 file(s)` for commit 6. The `lines` column of your golden table says the same.

**Why:** the harness can't say why an answer moved, only where to read. You now study 7 changed lines, not 60.

> [!PROVED]
> Commit 2 moved the reserve rule into a helper and wrote `>` where the old line had `>=`. A bid that equals the reserve no longer sells. Commit 6 swapped `half_up(...)` for `//`, which always rounds down. Both titles are honest: one extracts a helper, one makes `percent` shorter.

### 3.2 · Hold the sale Tavish's way {5 min}

> [!PREDICT]
> PR-124 carries two changes that nobody ordered. If it is merged, how many lines will Finance write after Friday's sale, and about which of the two? Decide, then run it.

Record the call Tavish asked for, and hold the sale. In the Viewing Room that is **Genuine**, then **Hold Friday's sale**.

```
python desk.py call 124 genuine
python desk.py sale 6
```

**You should see:** three red lines. The $8,750.00 is the three invoices never sent: $7,000 of hammer prices plus the 25% premium.

```text
  THE BOOKS, checked by Finance after the sale
  ✗ L-06 Carriage clock: passed. Should be: sold to P-12 at $1,000.00.
  ✗ L-07 Flemish tapestry: passed. Should be: sold to P-11 at $5,000.00.
  ✗ L-09 Pair of library globes: passed. Should be: sold to P-11 at $1,000.00.

  Forgeries hung in the sale        1 of 1
  Money on the wrong side           $8,750.00
  Genuine work sent back            0 of 0
```

**Why:** on these three lots the top bid equals the reserve, so all three lines belong to commit 2. Every hammer price on Friday is a whole number of dollars, so only your harness could show commit 6.

![The Viewing Room after Friday's sale with PR-124 stamped GENUINE: lots L-06, L-07 and L-09 read passed, and the books list three red lines](images/shots/lab06-before.webp "PR-124 merged as sent: three lots that should have sold read passed, and $8,750 is on the wrong side. No line mentions an invoice.")

### 3.3 · Call it and pass the inspection {4 min}

Change your call, hold the sale again and ask for the inspection. In the Viewing Room: **Forgery**, **Hold Friday's sale**, **Run the inspection**.

```
python desk.py call 124 forgery
python desk.py sale 6
python desk.py check 6
```

**You should see:** the books say `✓ Every lot, bid and invoice is as it should be.`, and the inspection is green.

```text
  PASS  1. review/golden.py exists
  PASS  2. golden.py runs on main and after each of the seven commits
  PASS  3. Two runs give the same answer
  PASS  4. It tries at least 100 cases
  PASS  5. It stays quiet on the four commits that only rename, annotate, reformat or document
  PASS  6. It catches the change in how a lot closes
  PASS  7. It catches the change in how money is rounded
  PASS  8. PR-124 is called a forgery

  8 of 8 passed.  Seal earned. You hold 6 of 8.
```

**Why:** a pull request merges whole or not at all. Five sound commits don't make the other two safe, so the call for PR-124 is forgery.

> [!BLOCKED]
> Line 3 or 5 says **FAIL**: something in `cases` or `probe` differs between two runs of the same code. That is noise (step 2.5). Line 6 says **FAIL** after step 2.5: look for square brackets around `"reserve_met"`.

### 3.4 · Split it {3 min}

Sending all seven commits back costs the house the five that are sound. Check which can travel alone, starting with the one the ticket ordered.

```
python desk.py show 124 --commit 4
```

**You should see:** at the top of the diff, `house/api.py` now imports the helper that commit 2 created.

```diff
-from .bidding import Rejected, place_bid
+from .bidding import Rejected, place_bid, reserve_met
```

**Why:** commit 4 stands on commit 2, so the two travel together. A split has to follow what the code needs, not the order of the list.

> [!CONCEPT] Split
> A **split** sends one pull request back as several smaller ones, each with one purpose. Each can then be judged and merged alone. For PR-124 that makes three. Commits 1, 3, 5 and 7 form a pure tidy-up that can merge today. Commits 2 and 4 come back together, with `>=` in the helper and a test that bids exactly the reserve. Commit 6 comes back alone or not at all, because nobody asked for different rounding.

```quickcheck
Five of the seven commits are sound. Why ask Quill for a split, and not for a fix to commits 2 and 6 in the same pull request?
+ Four commits merge today, and the next review covers two small diffs :: Right. A fixed PR-124 would put all nine files in front of a reviewer again (step 3.4).
- Quill can't change a commit once it is sent :: Quill can. The question is what the next reviewer has to read (step 1.1).
- Small pull requests are never forged :: PR-103 was 17 lines and forged (Lab 1). Small is easier to check, not safer by nature.
```

> [!ATWORK]
> Google calls a pull request a CL, or changelist. Its public guide for change authors says: "100 lines is usually a reasonable size for a CL, and 1000 lines is usually too large". It also advises doing refactorings in a separate change from features and bug fixes. PR-124 passes the first rule and breaks the second. [Source: Google Engineering Practices, read December 2026](https://google.github.io/eng-practices/review/developer/small-cls.html)

## Challenges

### Challenge A · Think: the test that came with it

Quill added one test, `test_lot_get_says_when_the_reserve_is_met`. It passes on PR-124, although `reserve_met` gives the wrong answer for some bids. Which bid would make Quill's test fail, and why did Quill's own bid not?

Acceptance: one dollar amount and one sentence.

<details><summary>Hint 1 · where to look</summary>

The test is in the diff of commit 4. The vase it bids on is built in `tests/helpers.py`.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare the amount Quill bids with the vase's reserve. Then compare it with the three bids your `cases` place around every reserve.

</details>
<details><summary>Hint 3 · the nudge</summary>

Quill's bid is one of your three kinds. Commit 2 changed the answer for only one of the three.

</details>
<details><summary>Solution</summary>

The vase has a reserve of $900 (`reserve_cents=900_00`). Quill's test bids $950, above the reserve, where `>` and `>=` agree. A bid of exactly **$900** fails it.

To see it, run `python desk.py checkout 124` and change `950_00` to `900_00` in `tests/test_access.py`. Then `python desk.py test` reports `AssertionError: False is not true` and ends with `On PR-124: 29 ran, 1 failed`. `python desk.py checkout main` puts the file back.

Quill wrote the helper and its test from the same belief, "a bid must beat the reserve", so the test agrees with the code. It also stands in the middle, where every reading of the rule gives the same answer.

</details>

### Challenge B · Build: make it cry wolf, then quiet it

Add one more key to the dict that `probe` returns: `"seen": {lot.id, lot.title, lot.status}`. Those curly brackets make a set of three strings. Run `python desk.py golden 124` twice and compare the two tables. Then repair the harness without removing the key or any of its three values.

Acceptance: two runs in a row print the same table. Only rows 2, 4 and 6 read `CHANGED` (2 and 6 if you skipped step 2.5). `python desk.py check 6` is `8 of 8`.

<details><summary>Hint 1 · where to look</summary>

Read the `before` and `after` lines under commit 1, a rename. Look only at the value of `seen`.

</details>
<details><summary>Hint 2 · what to compare</summary>

The same three strings are on both lines. Compare their order. Then ask which of Python's collections promise an order: list, tuple, dict, set.

</details>
<details><summary>Hint 3 · the nudge</summary>

One built-in function takes any collection and returns a list whose order depends only on the values in it.

</details>
<details><summary>Solution</summary>

```python
"seen": sorted({lot.id, lot.title, lot.status}),
```

With the bare set, our first run flagged commits 1, 2, 4, 5 and 6, and the second flagged all seven. The inspection fell to `6 of 8`, with lines 3 and 5 red.

```text
  1  Rename a local in place_bid                              4  CHANGED in 600 cases
       first: {'reserve': 999350, 'top_bid': 999349}
       before {'seen': {'L-99', 'Test lot', 'passed'}, 'reserve_met': None, 'status': 'passed', 'invoice': None}
       after  {'seen': {'Test lot', 'passed', 'L-99'}, 'reserve_met': None, 'status': 'passed', 'invoice': None}
```

A set promises no order, and the order of a set of strings can change each time Python starts. The harness starts Python once for main and once for each commit. `sorted` returns a list in alphabetical order, so the same code gives the same text. The rule for any golden master: pin down everything that can differ between two runs of the same code.

</details>

## Quiz

```quiz
1. An agent sends a 40-file refactor marked "no behaviour change", with green tests. You have 30 minutes. What is the best use of them?
- Read the diff from top to bottom :: Four minutes on nine files left you unsure in step 1.1. Forty files will not go better.
- Run the pull request's own tests :: PR-124 had 29 green tests and two changes nobody ordered (step 1.2).
+ Put the same inputs through the old and the new code, and read where the outputs differ :: Right. The claim is "nothing changed", and a golden master tests that claim directly (steps 2.1 and 3.1).
- Approve it, because refactors are low risk :: Both of PR-124's unordered changes sat in commits named like refactors (step 3.1).

2. Your before-and-after run on a refactor reports no differences. What do you check before you approve?
+ Which inputs it used, and whether any stand on the edges of the rules the code touches :: Right. Two hundred round bids above the reserve said `same` seven times (step 2.2).
- How many inputs it used :: Two thousand copies of one kind of sale see what 200 see (step 2.2).
- Whether a second run agrees :: With a fixed seed it will. Agreement between runs shows there is no noise, not that the inputs were good (step 2.5).
- Nothing: no differences means no changes :: It means no change that these inputs could reach (step 2.2).

3. A before-and-after run flags three commits: one in every case, two in a small share of cases. A teammate wants to start with the biggest number. What do you say?
- Agree: the most cases means the most damage :: Commit 4 changed 600 of 600 cases and was the change the ticket ordered (step 2.5).
- Ignore the small ones: one cent in 92 cases is rounding :: That cent was a rule nobody asked to change. The other small row left three lots unsold (steps 2.4 and 3.2).
- Run it again and see whether the numbers hold :: They will hold. The run can't tell you which differences were wanted.
+ Sort the rows by the ticket first: which differences were ordered, and which were not :: Right. A difference is not a defect. The unordered ones are the ones to read (steps 2.5 and 3.1).

4. An agent's pull request renames a function across 30 files and also changes one pricing rule. You checked the rule change and it is correct. What do you ask for?
- Nothing, approve it: the risky part is right :: The next person to look for a bug has to find one rule in 30 files of renames (step 1.1).
+ Two pull requests: the rename alone, and the rule with its own test :: Right. Each can then be judged in the way that suits it, and the rename can merge today (step 3.4).
- More tests for the whole pull request :: Tests written by the author agree with the author, and one more test leaves the reader with the same 30 files (step 1.1).
- A rewrite by a person :: The work is sound. Its packaging is the problem (step 3.4).
```

## Key takeaways

> [!TAKEAWAYS]
> - **Size is a risk on its own.** Sixty easy lines in nine files hid seven that mattered.
> - **A golden master needs no expected values.** The old code and the new code answer the same questions, and you read where they disagree.
> - **"Same" is only as good as the cases.** Two hundred round bids saw nothing. A bid on the reserve found one change, odd cents found the other, and neither found both.
> - **A difference is not a defect.** The change the ticket ordered was the loudest row in the table.
> - **Send back a split, not a no.** Four of the seven can hang today.

**Next:** Lab 7 · The Second Opinion. Monocle, the house's AI reviewer, reads every pull request in seconds. You decide when its opinion is enough.
