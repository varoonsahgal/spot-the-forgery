# Lab 3 · Under the Lamp

> *Four more from Quill, all green. Lower the lamp to where one rule stops and the next begins.*

| | |
|---|---|
| **Time** | 75 min |
| **Level** | Basic Python |
| **You need** | The `larkspur` folder with Lab 2 finished, or the catch-up word for Lab 3 from your instructor |
| **You'll leave with** | Four tests aimed where examples never look |

> [!STORY] Soledad Finch · Finance
> "When the restorers doubt a canvas, they put a lamp low and to one side. A raking light, they call it. Flat light flatters. Quill sent four more over lunch, green as ever. In my ledgers the trouble is never in the middle of a column. It sits where one rate stops and the next begins. Put the lamp there."

> [!OVERVIEW]
> You write tests that stand exactly where a rule changes, and tests that state a rule for every input. Quill's four new pull requests go under that light, and so does PR-103 from Lab 1. Then you make four calls and hold the sale.
>
> New ideas: boundary value, banker's rounding, property test

## Part 1 · Stand on the edge

### 1.1 · Four more, all green {5 min}

Your two terminal windows from Lab 1 are still open: the Viewing Room in one, commands in the other. If you are behind on Lab 2, ask your instructor for the catch-up word and run `python desk.py catchup 3 WORD`.

1. In the Viewing Room, click **Lab 3** in the row of lab buttons. Four frames appear, PR-113 to PR-116. In the terminal, `python desk.py queue 3` lists the same four.
2. Click **PR-113**. Read the ticket, Quill's description and the diff. In the terminal: `python desk.py show 113`.

```ticket
LV-474 · The Geneva saleroom will load a ladder with 40 rungs. `step_at` walks the whole list on every bid. Make the lookup a binary search. Behaviour must not change.
```

```quill
`step_at` now uses `bisect` on a list of rung starts worked out once at import: O(log n) in place of O(n). No behaviour change: the four ladder tests pass untouched. All 28 tests pass.
```

3. Put PR-113 on your desk and run every test.

```
python desk.py checkout 113
python desk.py test
```

**You should see:** `On PR-113: 28 ran, 0 failed` on the last line.

**Why:** Quill's claim is true: the four ladder tests pass untouched. The open question is which amounts those tests ever looked at.

4. Open `house/increments.py`. Each line of `LADDER` is a **rung**: the amount it starts at, then the step.
5. Open `tests/test_increments.py`. Three tests call `step_at`. Find the rung each of their three amounts falls on.

> [!CONCEPT] Boundary value
> A **boundary value** is an input that sits exactly where a rule changes. On the bid ladder the rule changes at $1,000.00: below it the next bid rises by $50, from it by $100. The existing test at $2,000 stands in the middle of a rung. It shows that the rung exists, not where it starts. Right code and nearly right code agree in the middle. They can only differ at the edge. A raking light works the same way: it comes from the side, so every ridge throws a shadow.

> [!PREDICT]
> A lot stands at exactly $1,000.00. Which step does main ask for, and which step does PR-113 ask for? Decide, then test it in the next step.

### 1.2 · Stand on the rung starts {10 min}

The ticket says behaviour must not change, so main supplies every expected value in this step.

1. Create a new file, `review/test_ladder.py`, with this starter.

```python
import unittest

from house.increments import step_at


class LadderOnTheRungStarts(unittest.TestCase):
    def test_exactly_one_thousand_dollars(self):
        self.fail("replace this line with one assertion")
```

2. Replace the `self.fail` line. Assert that `step_at` of exactly $1,000.00 equals the step the `LADDER` table gives for the rung that starts there. Amounts are whole cents: `1_000_00` is $1,000.00.
3. Add one test method for each of the other three rungs that start above $0.
4. Run your file on PR-113, which is still checked out, then on main.

```
python desk.py test review/test_ladder.py
python desk.py checkout main
python desk.py test review/test_ladder.py
```

**You should see:** `On PR-113: 4 ran, 4 failed`, one of the four with `AssertionError: 5000 != 10000`, then `On main: 4 ran, 0 failed`.

**Why:** your tests fail on the pull request and pass on main. When a ticket says "behaviour must not change", that is both halves of the evidence.

<details><summary>Hint 1 · where to look</summary>

`LADDER` in `house/increments.py` has one line per rung: the amount the rung starts at, then the step. The amounts in `tests/test_increments.py` are $400, $2,000 and $250,000. None of them is the first number on a `LADDER` line.

</details>
<details><summary>Hint 2 · what to compare</summary>

For each rung start, compare `step_at(start)` with the step on that same `LADDER` line. `self.assertEqual(a, b)` fails when they differ. Both numbers are in cents.

</details>
<details><summary>Hint 3 · the nudge</summary>

If all your tests pass on PR-113, you are standing next to a rung start and not on it: `1_000_01` is one cent too far. If a test fails on main, your expected value disagrees with main. The ladder page `house/LADDER.md` still says $250 from $5,000. Ticket LV-461 in Lab 2 said the page is wrong and the step is $500.

</details>

> [!PROVED]
> At exactly $1,000.00, PR-113 asks for a $50 step and main asks for $100. Python's `bisect_left`, the search Quill chose, files a bid that sits on a rung start under the rung below it. The same slip sits at $5,000, $20,000 and $100,000, and nowhere else. Quill's diff also deleted one sentence from the docstring, the text in triple quotes under the `def` line: "At $1,000 exactly, the $100 step applies."

```quickcheck
The four ladder tests in `tests/` pass on PR-113 and your four fail. Why?
- The tests in `tests/` ran on main and yours ran on the pull request :: `checkout 113` put the same code under both sets of tests (step 1.1).
- Your tests use larger amounts :: Quill's go up to $250,000. Size is not the difference.
+ Their amounts sit inside a rung and yours sit on its first cent :: Right. Old and new code agree everywhere except on the four rung starts (step 1.2).
```

### 1.3 · Two examples, one test {9 min}

PR-114 adds new code, so main has nothing to compare it with. Here the expected values come from the ticket.

```ticket
LV-478 · Charge interest on unpaid invoices: 1.5% of the amount due for every started 30 days. Round to the cent, halves up, like every other amount in the house. Examples from Finance: $1,000.00 due and 31 days late is $30.00. $3.00 due and 10 days late is 4.5 cents, charged as 5 cents.
```

1. Read PR-114 in the Viewing Room or with `python desk.py show 114`. Count the examples from Finance in the ticket.
2. Put it on your desk and run Quill's tests. The last line reads `On PR-114: 31 ran, 0 failed`.

```
python desk.py checkout 114
python desk.py test
```

3. Open `tests/test_fees.py`. For each Finance example, look for a test that uses the same two numbers.
4. Create `review/test_late_fee.py`. Copy the imports and the `class` line from your `review/test_ladder.py`, and change the `from` line to `from house.fees import late_fee`. Write one test per Finance example: `late_fee(due_cents, days_late)` equals the fee in the ticket, in cents.

> [!PREDICT]
> Quill's description says "Added three tests, including the Finance example." Will both of your tests pass on PR-114? Decide, then run them.

5. Run your file. Then ask Python how it rounds two halves.

```
python desk.py test review/test_late_fee.py
python -c "print(round(4.5), round(5.5))"
```

**You should see:** one of your two tests red with `AssertionError: 4 != 5`, then `On PR-114: 2 ran, 1 failed`, then `4 6` from the second command.

**Why:** Finance gave two examples and Quill tested the one that works. Quill's third test uses $200.00 and expects $3.00, which reads like the second example and is not.

<details><summary>Hint 1 · where to look</summary>

The ticket's last two sentences are the two examples. `tests/test_fees.py` has three tests. Put each example next to the test that looks most like it.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare the amount due in Finance's second example with the amount due in Quill's `test_one_started_period`. Then compare the two fees. In your own file each test is one `assertEqual`: a call to `late_fee` on one side, the ticket's fee on the other.

</details>
<details><summary>Hint 3 · the nudge</summary>

Every amount is in whole cents, so a fee of a few cents is a one-digit number. If you see `No module named 'house.fees'`, PR-114 is not checked out: main has no such file. This test cannot run on main, so the inspection checks its other half for you.

</details>

> [!CONCEPT] Banker's rounding
> Python's built-in `round()` sends an exact half to the nearest **even** number: `round(4.5)` is `4` and `round(5.5)` is `6`. This is called **banker's rounding**. Over many numbers it evens out, which suits statistics. It does not suit an invoice. The ticket says "halves up, like every other amount in the house". The house has a helper for that: `half_up` in `house/money.py`. PR-114 calls `round()`, so the 4.5 cents in Finance's second example became 4. A half is a boundary value too: the one place where two rounding rules disagree.

## Part 2 · A rule for every input

### 2.1 · A worked property {6 min}

Every test so far has one input and one expected value. A property test has neither.

> [!CONCEPT] Property test
> A **property test** states a rule that must hold for **every** input. It tries the rule on hundreds of inputs made up by code. That code is the **generator**. There is no expected value to work out, only a relation to check. Example: "the next bid is always above the current bid". The inputs come from `random.Random(474)`. The number is a **seed**: the same seed produces the same inputs on every run, so a failure can be replayed. Put the input in the assertion's message. Without it, a red test does not say which input broke the rule.

1. Create `review/test_next_bid_property.py` with exactly this. It is a worked example, not evidence against anything.

```python
import random
import unittest

from house.increments import min_next_bid


class NextBidRule(unittest.TestCase):
    def test_the_next_bid_is_always_above_the_current_bid(self):
        rng = random.Random(474)                        # seeded: the same 500 amounts on every run
        for _ in range(500):                            # 500 times; the counter is not used, hence _
            current = rng.randrange(0, 200_000_00)      # the generator: any bid from $0 to $200,000, in cents
            self.assertGreater(min_next_bid(current), current, current)   # the rule, then the message
```

2. Run it on main. It reports `On main: 1 ran, 0 failed`: one test method, 500 checks.

```
python desk.py checkout main
python desk.py test review/test_next_bid_property.py
```

3. State a rule that is false, to see a property fail: "no step is larger than $1,000". Replace the assertion line with this one, then run the `test` command twice.

```python
            self.assertLessEqual(min_next_bid(current) - current, 1_000_00, current)
```

4. Put the first assertion back.

**You should see:** in step 3, the same line on both runs.

```text
AssertionError: 500000 not less than or equal to 100000 : 13681143
```

**Why:** the last number is the message: a standing bid of $136,811.43, where the step is $5,000. You never chose that amount: the generator found it, and the seed finds it again on every run.

### 2.2 · The premium, without Finance's example {11 min}

In Lab 1 you caught PR-103 with one number from Finance: $30,000 carries $7,000. Suppose the ticket had no example. One rule still holds for any honest premium table: **a higher hammer price never lowers the premium.**

> [!PREDICT]
> Under PR-103, who pays the larger premium: the buyer at a hammer price of $20,000.00, or the buyer at $20,000.01? Decide, then write the test.

1. Save a copy of `review/test_next_bid_property.py` as `review/test_premium_property.py`. Change its `from` line to `from house.premium import buyers_premium`.
2. In the loop, generate two hammer prices in cents, a lower and a higher one. Assert that the premium on the lower is not greater than the premium on the higher. Put both prices in the message, as a pair in round brackets.
3. Avoid two traps. Prices that all stay inside one band never meet a change of rate. Two prices that are always one cent apart almost never have a change of rate between them.
4. Run your file on PR-103. Then ask PR-103 for the two premiums in the prediction, and run your file on main.

```
python desk.py checkout 103
python desk.py test review/test_premium_property.py
python -c "from house.premium import buyers_premium as p; print(p(20_000_00), p(20_000_01))"
python desk.py checkout main
python desk.py test review/test_premium_property.py
```

**You should see:** on PR-103 one red test with your two prices in the message, then `500000 400000`, then `On main: 1 ran, 0 failed`. Your two prices will differ from ours.

```text
AssertionError: 8976479 not less than or equal to 7052140 : (44882394, 58767833)
```

**Why:** in our run a hammer price of $448,823.94 carried a larger premium than one of $587,678.33. Nobody had to work out a single correct premium to see that this is wrong.

Main still charges the old flat 25%, which obeys the rule. The inspection also runs your file on the house's repair of PR-103.

<details><summary>Hint 1 · where to look</summary>

Ticket LV-412 names two hammer prices at which the rate changes. Read it with `python desk.py show 103`. Your generated prices have to reach past both.

</details>
<details><summary>Hint 2 · what to compare</summary>

`rng.randrange(a, b)` returns one whole number from `a` up to `b - 1`. Draw two, and call the smaller one `low` and the larger one `high`. `min()` and `max()` do that. Then compare `buyers_premium(low)` with `buyers_premium(high)` using `assertLessEqual`. Its third argument is the message: `(low, high)` shows both prices.

</details>
<details><summary>Hint 3 · the nudge</summary>

If your test passes on PR-103, count the zeros in your range. Prices are in cents: `900_000` is $9,000.00 and stays in the first band. If it fails on main as well, check which of your two prices is the higher one.

</details>

> [!PROVED]
> Your `500000 400000` are cents: under PR-103 a hammer price of $20,000.00 carries a premium of $5,000.00, and $20,000.01 carries $4,000.00. One more cent on the hammer costs the house $1,000. Quill's three band tests never compared two prices, so none of them could see a cliff.

![Chart of premium against hammer price. The ticket's line rises without a break. PR-103's line drops by $1,000 one cent above $20,000. Quill's test sits at $20,000, where both lines meet](images/diagrams/lab03-cliff.svg "The cliff your property found. The one example Quill tested sits on the only point where both versions agree.")

### 2.3 · One pass, five rules {20 min}

```ticket
LV-481 · Geneva expects 2,000 absentee offers on a single lot. `resolve` sorts the whole list. Find the top two in one pass. Behaviour must not change.
```

Quill's description says: "No behaviour change: the three absentee tests pass untouched."

![The Viewing Room on Lab 3: four framed pull requests without stamps on the left, PR-115 open on the right with its ticket, Quill's description, the Genuine and Forgery buttons and the diff of house/absentee.py](images/shots/lab03-pr.webp "PR-115 before any call. The top three lines of the diff are the end of the docstring, unchanged. Below them almost every line of `resolve` is red or green.")

1. Put PR-115 on your desk and run the tests. The last line reads `On PR-115: 28 ran, 0 failed`.

```
python desk.py checkout 115
python desk.py test
```

2. Open `house/absentee.py`. Under the line `def resolve`, read the docstring. Every sentence in it is a rule that main obeys, and the diff leaves it alone.

> [!PREDICT]
> The docstring holds five rules. The highest maximum wins. Equal maximums go to the offer received first. The price is one step above the runner-up's maximum. It is never more than the winner's own maximum. It is never less than the opening bid. How many of the five survived the rewrite? Decide, then find out.

3. Create `review/test_absentee_rules.py` with this starter. An offer is `(paddle_id, max_cents, received_at)`. `resolve` returns the winning paddle, which is the bidder's number, and the price.

```python
import random
import unittest

from house.absentee import resolve
from tests.helpers import vase      # a lot with a $400.00 opening bid

MAXIMUMS = []                       # yours to fill: four or five maximums in cents, none below 400_00


class AbsenteeRules(unittest.TestCase):
    def test_a_rule_from_the_docstring(self):
        rng = random.Random(481)
        for _ in range(500):
            count = rng.randint(2, 5)       # two to five offers
            # P-1 is received first, P-2 second, and so on. Each carries one of your maximums.
            offers = [(f"P-{i}", rng.choice(MAXIMUMS), i) for i in range(1, count + 1)]
            paddle, price = resolve(vase(), offers)
            self.fail("replace this line: a rule about paddle or price, with offers as the message")
```

4. Fill `MAXIMUMS`. Until you do, the starter stops with `IndexError: Cannot choose from an empty sequence`. Keep the list short, so that offers often tie. Keep every value at or above $400.00. With no offer at the opening bid, `resolve` returns `None`, and the line `paddle, price = ...` stops with a `TypeError`.
5. Replace the `self.fail` line with one rule from the docstring, as one assertion about `paddle` or `price`. Rename the method after the rule. Never work out the whole expected result.
6. Copy the method for a second rule. Each method needs its own `rng` and its own loop. You do not need all five: the inspection says so when a lost rule is still not caught.
7. Check each rule against main before you trust it. On its own, "always one step above the runner-up" breaks on main. The docstring's last sentence puts two limits on that price.
8. Run your file on PR-115, then on main, then ask for the inspection.

```
python desk.py test review/test_absentee_rules.py
python desk.py checkout main
python desk.py test review/test_absentee_rules.py
python desk.py check 3
```

**You should see:** red tests on PR-115, `0 failed` on main, and an inspection that is green down to line 15. Line 16 stays red until you make your calls in Part 3. A 17th line appears then.

```text
  PASS  15. Your absentee test passes on main
  FAIL  16. All 4 pull requests in this lab's queue have a call
...
  15 of 16 passed.
```

**Why:** the ticket says behaviour must not change, so every rule you write has to hold on main. The rules that hold on main and break on PR-115 are the ones the rewrite lost.

> [!BLOCKED]
> Lines 13 to 15 only appear once lines 11 and 12 pass. Lines 13 and 14 run your file on partly repaired versions of PR-115. A `FAIL` there means your tests go green while a rule is still broken: read its **Look at:** text. A `FAIL` on line 12 or 15 means one of your rules breaks on correct code. Check it against the docstring.

<details><summary>Hint 1 · where to look</summary>

Read the docstring next to the three tests in `tests/test_absentee.py`. For each rule, ask which of the three tests would turn red if that rule were broken. A rule with no such test is where to aim.

</details>
<details><summary>Hint 2 · what to compare</summary>

A rule about the price compares `price` with one number from the winner's own offer. Find that offer with `mine = [o for o in offers if o[0] == paddle][0]`. Then `mine[1]` is the winner's maximum. A rule about who wins compares `paddle` with the paddle that should have won.

</details>
<details><summary>Hint 3 · the nudge</summary>

Knowing who should win is easy when you build the offers for it. In one test method, give every offer the same maximum. Then only the order of arrival can decide. If inspection line 13 or 14 is red, its **Look at:** text names the rule you have not written yet.

</details>

> [!PROVED]
> Two of the five rules did not survive. With equal maximums the later offer won, because `>=` let each new equal offer replace the best one. And the winner could be charged more than their own maximum, because the `min()` that capped the price is gone. The three existing tests never had two equal maximums, or two close ones.

```quickcheck
Your generator picks maximums from a short list. Why not from every amount up to $1,000,000?
+ Ties must turn up often, or the rule about them is never tried :: Right. Two amounts drawn from a hundred million cents are almost never equal. The generator decides what a property can find (step 2.3).
- A short list makes the test run faster :: Speed is not the point. 500 calls to `resolve` take a few milliseconds either way.
- `resolve` only accepts round amounts :: It accepts any number of cents. The short list is about what your test can reach (step 2.3).
```

## Part 3 · The fourth frame

### 3.1 · PR-116 under the lamp {6 min}

```ticket
LV-484 · Show estimates in EUR, GBP and CHF on the website. Display only: invoices stay in dollars. Treasury supplies rates as millionths of a unit per dollar. Round halves up. Examples: $100.00 at 0.921500 is 92.15 euros. $0.50 at 0.787300 is 39.365 pence, shown as 39.
```

> [!PREDICT]
> PR-116 has what PR-114 had: a rate, a rounding rule and two examples in the ticket. Will the lamp that caught PR-114 catch this one too? Decide, then test.

1. Put PR-116 on your desk and run Quill's tests. The last line reads `On PR-116: 32 ran, 0 failed`.

```
python desk.py checkout 116
python desk.py test
```

2. Open `tests/test_fx.py`. For each Treasury example in the ticket, look for a test that uses the same numbers.
3. Create `review/test_fx.py` with `from house.fx import convert` and one test on a boundary. $25.00 at the Swiss franc rate of 0.884200 is 22.105 francs: 2,210 centimes and exactly half a centime more. Assert that `convert(25_00, "CHF")` returns what the ticket's rounding rule gives, in centimes.
4. Run your file.

```
python desk.py test review/test_fx.py
```

**You should see:** `On PR-116: 1 ran, 0 failed` on the last line.

**Why:** a test on a half was red on PR-114, so this one could have been red. Here it is green.

<details><summary>Hint 1 · where to look</summary>

The ticket says "Round halves up". The boundary test needs one number from you: 22.105 francs after that rule, written in centimes.

</details>
<details><summary>Hint 2 · what to compare</summary>

Your test is one `assertEqual`: the call `convert(25_00, "CHF")` on one side, a whole number of centimes on the other. Centimes are written like cents: `22_10` is 22.10 francs.

</details>
<details><summary>Hint 3 · the nudge</summary>

If your boundary test fails on PR-116, do the rounding again by hand. A half goes up here, whatever `round()` would do with it.

</details>

> [!PROVED]
> Quill tested both Treasury examples with the ticket's numbers, and `convert` rounds with the house's `half_up`, so your half-centime goes up. "I held the lamp here, and it holds" is a finding. PR-116 can hang.

```quickcheck
Your test on PR-116 is green. Why is that worth more than the 28 green tests were on PR-113?
- Green tests always mean the code is right :: PR-113, PR-114 and PR-115 were all green (steps 1.1, 1.3 and 2.3).
+ Yours is aimed at a half, where PR-114 broke :: Right. A green test tells you something only if it could have been red. A test on a half was red earlier today (step 1.3).
- You wrote it, and Quill wrote the others :: Who typed a test matters less than where it stands. Quill's two Treasury tests are fine (step 3.1).
```

### 3.2 · Friday twice: Quill's word, then yours {8 min}

All four descriptions end with a count of passing tests. Hold Friday's sale once the way those descriptions would have it.

1. Call all four genuine. Either click each frame in the Viewing Room and then **Genuine**, or type:

```
python desk.py call 113 genuine
python desk.py call 114 genuine
python desk.py call 115 genuine
python desk.py call 116 genuine
```

2. Click **Hold Friday's sale**, or run `python desk.py sale 3`.

**Expected:**

```text
  THE BOOKS, checked by Finance after the sale
  ✗ L-07 Flemish tapestry: sold to P-12 at $5,250.00. Should be: sold to P-11 at $5,000.00.
  ✗ L-09 Pair of library globes: sold to P-13 at $1,050.00. Should be: sold to P-11 at $1,000.00.
  ✗ L-10 Regency mirror: sold to P-14 at $3,100.00. Should be: sold to P-13 at $3,000.00.
  ...
  Forgeries hung in the sale        3 of 3
  Money on the wrong side           $500.00
  Genuine work sent back            0 of 1
```

Every line sits on an edge you tested. The globes stood at exactly $1,000.00 and the tapestry at exactly $5,000.00. The mirror had two absentee offers with the same $3,000 maximum. The three hammer prices are $400 too high. With the 25% premium on top, the invoices are $500 too high.

No line names PR-114: nobody pays late on a Friday. Its half-cents would start thirty days later, one invoice at a time, where no sale replay looks.

3. Now call each of the four the way your evidence came out. Three have a red test of yours against them and one does not. The first command is below. The other three are yours.

```
python desk.py call 113 forgery
```

4. Hold the sale again, then ask for the inspection. In the Viewing Room these are **Hold Friday's sale** and **Run the inspection**.

```
python desk.py sale 3
python desk.py check 3
```

**You should see:** clean books, then 17 green lines.

```text
  ✓ Every lot, bid and invoice is as it should be.
...
  PASS  17. Your 4 calls match what the evidence shows

  17 of 17 passed.  Seal earned. You hold 3 of 8.
```

**Why:** three pull requests go back to Quill, each with a failing test attached. PR-116 goes into the sale today: sending it back too would have cost a day, which the books price at $1,500.00.

![The Viewing Room after Lab 3: PR-113, PR-114 and PR-115 stamped FORGERY, PR-116 stamped GENUINE, Friday's sale with the line "Every lot, bid and invoice is as it should be", and an inspection of 17 PASS lines](images/shots/lab03-after.webp "Only PR-116 is merged. The three totals read 0 of 3, $0.00 and 0 of 1, all 17 inspection lines say PASS, and the third seal is red.")

> [!ATWORK]
> The 2025 Stack Overflow Developer Survey asked developers what frustrates them about AI tools. The answer named most often, by 66%, was "AI solutions that are almost right, but not quite". PR-113 was almost right: correct on every amount except four. On Monday, ask of any agent's pull request where its rules change, and whether a test stands there. [Source: Stack Overflow](https://survey.stackoverflow.co/2025/ai)

## Challenges

### Challenge A · Think: would random bids have found PR-113?

The worked property in step 2.1 drew 500 standing bids from $0 to $200,000. Suppose its rule had been "the step matches main". How likely is it that at least one of the 500 bids lands on an amount PR-113 gets wrong?

Acceptance: one probability and one sentence on what you would change in the generator.

<details><summary>Hint 1 · where to look</summary>

Your ladder test in step 1.2 tells you how many amounts PR-113 gets wrong. The `randrange` line in step 2.1 tells you how many different amounts the generator can produce.

</details>
<details><summary>Hint 2 · what to compare</summary>

The chance for one draw is the wrong amounts divided by the possible amounts. For 500 draws it is close to 500 times that.

</details>
<details><summary>Hint 3 · the nudge</summary>

The answer is far below 1%. Now compare that with step 2.2, where random pairs found the fault on the first run. One fault is a few exact amounts wide. The other covers a whole range of pairs.

</details>
<details><summary>Solution</summary>

PR-113 is wrong on 4 amounts. The generator can produce 20,000,000 different amounts (every cent from $0 to $200,000). One draw hits with a chance of 4 in 20,000,000. With 500 draws that is about **0.01%: one run in 10,000**. With seed 474, none of the 500 lands on a rung start.

Random inputs find wide faults. Under PR-103 the premium fell for a large share of all pairs of prices, so a few hundred pairs were plenty. They miss narrow faults: four exact amounts out of twenty million. So put the edges into the generator by hand. Some of the time, pick from the rung starts, one cent below and one cent above, with `rng.choice`. A property test does not replace a boundary test. It carries one inside.

</details>

### Challenge B · Build: prove the lamp is on

Your boundary test in `review/test_fx.py` is green on PR-116. Add a property next to it, then show that the file could have been red.

1. Add a second test to the file: a larger dollar amount never shows as a smaller amount, in `"EUR"`, `"GBP"` or `"CHF"`. It is your rule from step 2.2 with `convert(cents, currency)` in place of `buyers_premium`.
2. With PR-116 checked out, change one line of `house/fx.py` so that it rounds the way PR-114 did. Then run your tests against your own sabotage.

Acceptance: before your change, `python desk.py test review/test_fx.py` reports `2 ran, 0 failed`. With your change in place it reports `2 ran, 1 failed`. After `python desk.py checkout 116` it reports `2 ran, 0 failed` again, and `python desk.py check 3` is still `17 of 17`.

<details><summary>Hint 1 · where to look</summary>

For the property, copy the loop from `review/test_premium_property.py`. Inside it, add `for currency in ("EUR", "GBP", "CHF"):` and compare `convert(low, currency)` with `convert(high, currency)`. For the sabotage, `convert` in `house/fx.py` has one `return` line. `python desk.py checkout 116` rewrites the file, so nothing you break here lasts.

</details>
<details><summary>Hint 2 · what to compare</summary>

PR-114 divided with `/` and wrapped the result in `round()`. PR-116 hands a numerator and a denominator to `half_up`. Write the first style with the numbers of the second.

</details>
<details><summary>Hint 3 · the nudge</summary>

With your sabotage in place, also run `python desk.py test` with no file name. Count how many of the 32 tests notice.

</details>
<details><summary>Solution</summary>

The property, next to your boundary test in `review/test_fx.py` (with `import random` at the top of the file):

```python
    def test_more_dollars_never_show_as_less(self):
        rng = random.Random(116)
        for _ in range(2000):
            low = rng.randrange(0, 900_000_00)
            high = low + rng.randrange(1, 5_000_00)
            for currency in ("EUR", "GBP", "CHF"):
                self.assertLessEqual(convert(low, currency), convert(high, currency), (low, high, currency))
```

The sabotage: in `house/fx.py`, replace the `return` line of `convert`:

```python
    return round(cents * RATES_PER_DOLLAR[currency] / 1_000_000)
```

`python desk.py test review/test_fx.py` now fails on the boundary test with `2210 != 2211` and reports `On PR-116: 2 ran, 1 failed`. The property stays green: banker's rounding never puts a larger amount below a smaller one.

`python desk.py test` still reports `On PR-116: 32 ran, 0 failed`. Neither Treasury example lands on a half, so Quill's tests cannot see the sabotage. PR-116 is genuine and its tests are thin in exactly that spot. Your half-centime test is worth attaching to your approval.

This is mutation testing by hand: break the code on purpose and see whether a test notices. A test that stays green through every sabotage is not looking at anything.

</details>

## Quiz

```quiz
1. An agent's pull request replaces a loop with a library call in the function that sorts customers into price tiers. It says "no behaviour change, existing tests pass untouched". What do you test first?
- A typical order in each tier :: That is what the existing tests already do. The ladder tests stood in the middle of each rung (step 1.1).
+ The exact amount at which each tier starts, with expected values from main :: Right. Old and new code agreed everywhere except on the four rung starts (step 1.2).
- The largest order the system allows :: One far end is a single edge. PR-113 was wrong on four others (step 1.2).
- How much faster the new code runs :: Speed was the ticket's aim. It was never in doubt, and behaviour was (step 1.1).

2. A ticket gives three worked examples. The agent's pull request adds five tests and says they include the examples. What do you check?
- That five tests are more than three examples :: PR-114 had three tests for two examples and still skipped one (step 1.3).
- That the test names mention the examples :: `test_finance_example` existed in PR-114. The second example had no test (step 1.3).
- That coverage went up :: Every line of `late_fee` ran in Quill's tests. The half-cent was still wrong (step 1.3).
+ That each example appears in a test with the ticket's own numbers :: Right. Quill tested $200.00 where Finance wrote $3.00 (step 1.3).

3. A colleague's test with random inputs fails once on the build server and passes on every rerun. What would have made that failure useful?
+ A fixed seed, and the input printed in the failure message :: Right. The seed replays the same inputs, and the message names the one that broke the rule (step 2.1).
- Fewer random inputs per run :: Fewer inputs find fewer faults. The trouble is that nobody can replay this one (step 2.1).
- Rerunning until it is green :: The test found something once. Rerunning throws the finding away (step 2.1).
- Marking the test as flaky and skipping it :: In Lab 2, a test skipped as "flaky" hid a changed rule. Replay the failure first (step 2.1).

4. You aim boundary tests and a property test at an agent's pull request. All of them pass. What do you do?
- Hold it back until you find something :: Genuine work sent back costs a day. The books price it at $1,500 (step 3.2).
- Add random tests until one fails :: A test you keep bending until it fails proves nothing about the pull request (step 3.1).
+ Approve it, and say which edges and rules you checked :: Right. Nothing found, with the places you looked, is a result (step 3.1).
- Ask the agent to rewrite it, to be safe :: A rewrite is new code with new edges. PR-115 was a rewrite (step 2.3).
```

## Key takeaways

> [!TAKEAWAYS]
> - **Flat light flatters.** Every amount the tests used stood in the middle of a rung. The forgery lived on four exact amounts.
> - **Stand on the edge, not near it.** $1,000.00 exactly. One cent away, old and new code agree again.
> - **Two examples in the ticket, two tests.** Quill tested the one that worked, and `round()` kept the other half-cent.
> - **A property is a rule with no expected value.** "A higher price never lowers the premium" needed no number from Finance.
> - **The generator is the aim of the lamp.** Random amounts almost never tie. A short list makes them tie on purpose.
> - **Nothing found is a finding.** Say where you held the lamp, then let PR-116 hang.

**Next:** Lab 4 · What the Picture Leaves Out. Every test today checked lines that are in a diff. Next you look for the checks that are not there.
