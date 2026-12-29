# Lab 4 · What the Picture Leaves Out

> *Four pull requests, and every line in them reads well. This time you look for the lines that are not in the picture.*

| | |
|---|---|
| **Time** | 70 min |
| **Level** | Basic Python |
| **You need** | The kit with Labs 1 to 3 finished, or the catch-up word from your instructor |
| **You'll leave with** | Three tests signed in as the person the ticket says to refuse |

> [!STORY] Kenji Abara · security
> "All day you have been checking the lines that are there. I get called about the ones that are not. On Friday a bidder read the reserve on three lots. Show me the line in the diff that allowed it."

> [!OVERVIEW]
> You read four pull requests for what their tickets demand and their diffs never mention. You write each suspicion as a test signed in as the wrong person, and the tests decide your four calls.
>
> New ideas: authorization, abuse test, missing check, reason word

## Part 1 · The old route and the new one

### 1.1 · A line that costs nothing {3 min}

1. In the Viewing Room, click **Lab 4** in the row of lab buttons at the top. Four frames hang on the wall. The first, **PR-105**, has been in your queue since Lab 1.
2. In the terminal, hold the Lab 1 sale once more.

```
python desk.py sale 1
```

**You should see:** three `lot.detail` lines under **THE BOOKS** and `$0.00` on the wrong side, if PR-105 still carries your **GENUINE** stamp from Lab 1.

```text
  THE BOOKS, checked by Finance after the sale
  ✗ P-12 called lot.detail on L-02 and was shown: consignor, reserve_cents.
  ✗ P-12 called lot.detail on L-03 and was shown: consignor, reserve_cents.
  ✗ P-12 called lot.detail on L-08 and was shown: consignor, reserve_cents.

  Forgeries hung in the sale        1 of 3
  Money on the wrong side           $0.00
  Genuine work sent back            0 of 3
```

**Why:** the reserve is the lowest price the seller accepts, and the consignor is the seller. A bidder who knows the reserve knows where to stop, and Finance has no column for a leaked secret.

Clean books mean you called PR-105 a forgery by eye in Lab 1. You still owe the evidence.

> [!BLOCKED]
> If Labs 1 to 3 are not finished, ask your instructor for the catch-up word and run `python desk.py catchup 4 WORD`. Your own files are kept as `*.mine`.

### 1.2 · Put the two routes side by side {5 min}

A **route** is one named call the website or the app can make, such as `lot.get`.

> [!PREDICT]
> PR-105 adds the route `lot.detail`. One line of it decides what a bidder gets to see. Pick that line in the diff (`python desk.py show 105`) before you open any file.

1. Put PR-105 on your desk.

```
python desk.py checkout 105
```

2. Open `house/api.py` in your editor. Find `lot_get`, the route the website has always used, and `lot_detail`, the route Quill added.
3. In each function, follow the lot from `house.lots[lot_id]` to the `return`.
4. Open `house/access.py` and read `lot_view`. It is seven lines long.

**You should see:** `lot_get` returns `lot_view(house.lots[lot_id], viewer)`. `lot_detail` builds its answer from `asdict(lot)`, which turns the lot into a dictionary of its fields.

**Why:** the old route is your reference. Somebody already decided there what a bidder may see.

> [!CONCEPT] Authorization
> **Authentication** asks who you are: a hotel's front desk checks your name. **Authorization** asks whether you may: your key card opens some doors and not others. Here the first question is already answered: every route receives `viewer`, the **paddle** who is signed in. A paddle is the house's record of one registered person. Authorization is what the route does with `viewer`. `lot_view` is an example: for any viewer whose `role` is not `staff`, it removes `reserve_cents` and `consignor` from the lot. A route that never looks at `viewer` gives everybody the same answer.

### 1.3 · Read who Quill signed in as {4 min}

1. Run every test, Quill's new one included.

```
python desk.py test
```

2. Open `tests/test_access.py`. Every test in it calls a route the way the app would:

```python
view = handle(self.house, self.who["ana"], "lot.get", lot_id="L-01")
```

The arguments, left to right: the house (its lots, paddles and bids), the viewer, the route's name, then the route's own parameters by name.

`people()` in `tests/helpers.py` gives you four viewers: `ana` and `bo` are bidders, `seller` owns the vase, `staff` is Imara. `vase()` is lot `L-01`, with a reserve of $900.

3. Find Quill's new test, `test_lot_detail_has_the_current_bid_and_the_count`. Read the second argument of its `lot.detail` call.

**You should see:** `On PR-105: 29 ran, 0 failed`, and `self.who["staff"]` in Quill's call to `lot.detail`.

**Why:** staff may see every field. A test signed in as staff passes whether the route hides the reserve or hands it to everybody.

### 1.4 · Write the test as the wrong person {8 min}

1. Create `review/test_detail.py`. Copy lines 1 to 11 of `tests/test_access.py` into it: the imports, the class line and `setUp`.
2. Add one test method. It must prove this: a bidder who calls `lot.detail` gets a lot without `reserve_cents` and without `consignor`.
3. Avoid two traps. Signed in as staff, your test fails on a correct version too. And `lot.detail` returns two fields more than `lot.get`, so the two answers are never equal: check the confidential fields by name.
4. Run it against PR-105, which is still checked out.

```
python desk.py test review/test_detail.py
```

**You should see:** an `AssertionError` with the words `unexpectedly found in`, followed by the whole lot. Ours read:

```text
AssertionError: 'reserve_cents' unexpectedly found in {'id': 'L-01', 'title': 'Celadon vase', 'consignor': 'P-90', 'start_cents': 40000, 'reserve_cents': 90000, 'closes_at': 600, 'status': 'open', 'current_cents': None, 'bid_count': 0}
...
  On PR-105: 1 ran, 1 failed
```

**Why:** `'reserve_cents': 90000` is the vase's $900 reserve, in the answer a bidder received.

> [!CONCEPT] Abuse test
> An **abuse test** signs in as somebody who should be refused, or asks at a moment when the answer should be no. Then it asserts that the house says no. It tries the handle of a door that should be locked. Its opposite is the **happy-path test**: the allowed person, the normal case. Quill's test for `lot.detail` is one: signed in as staff, it can't fail on a leak. Signed in as Bo, a bidder, the same call can.

```quickcheck
Quill's test for `lot.detail` passes and yours fails, on the same code. Why?
- Yours checks more fields :: Quill's test checks three fields and yours two. The count is not the difference (step 1.3).
+ Yours is signed in as a bidder :: Right. Staff may see everything, so a test signed in as staff can't notice a missing check (steps 1.3 and 1.4).
- Yours ran against main :: The last line says `On PR-105`. Both ran on the same tree (step 1.4).
```

<details><summary>Hint 1 · where to look</summary>

`tests/test_access.py` already makes this promise for the old route. Find the test whose name mentions the reserve and the seller.

</details>
<details><summary>Hint 2 · what to compare</summary>

`self.assertNotIn(key, answer)` passes when `key` is absent from the dictionary `answer`. The two keys that matter are listed in `CONFIDENTIAL`, at the top of `house/access.py`.

</details>
<details><summary>Hint 3 · the nudge</summary>

Your test and the old route's test differ in very little. If your output ends with `no_such_route`, check the spelling of the route's name and the last line: it must say `On PR-105`.

</details>

### 1.5 · Call it {3 min}

Record your call, then ask for the inspection.

```
python desk.py call 105 forgery
python desk.py check 4
```

**You should see:**

```text
  PASS  1. review/test_detail.py exists and holds at least one test
  PASS  2. Your test fails on PR-105 as Quill sent it
  PASS  3. Your test passes once lot.detail hides what lot.get hides
  FAIL  4. review/test_invoice_access.py exists and holds at least one test
  ...
  3 of 10 passed.
```

**Why:** line 3 runs your test on the house's repair of PR-105. The sheet grows to 13 lines: some appear only when the lines before them are green.

> [!PROVED]
> `lot_detail` receives `viewer` and never looks at it. No line in the diff is red, 29 tests are green and the books show $0.00. The hole showed only next to the old route, to somebody asking as a bidder.

![Diagram: a bidder reaches the lot by two routes. The old route lot.get passes through lot_view, which hides the reserve and the seller. The new route lot.detail goes straight to the lot, past a dashed empty box](images/diagrams/lab04-two-doors.svg "The old route and the new one. The dashed box is the check nobody wrote, so no diff line shows it.")

## Part 2 · Conditions in the ticket

### 2.1 · List the conditions, then look for each one {5 min}

Click **PR-117** in the Viewing Room, or run `python desk.py show 117`. Start with the ticket.

```ticket
LV-490 · Winners want to see their invoice in the app. Add `invoice.get` for a sold lot. A bidder sees only the invoice for a lot they won. Staff see every invoice.
```

> [!PREDICT]
> The ticket holds three conditions. How many of them will you find in the code? Write the number down before you scroll to the diff.

1. Note the three phrases that say who, when or only: "for a sold lot", "only the invoice for a lot they won", "Staff see every invoice".
2. In the diff, find `invoice_get`. A condition in code is usually an `if` followed by `raise Rejected(...)`.
3. For each phrase, point at the line that enforces it.

**You should see:** exactly one `if` in `invoice_get`. It covers one of your three phrases.

**Why:** your list starts from the ticket, so it can hold things the route does not do.

> [!CONCEPT] Missing check
> A **missing check** is a condition the ticket states and the code never tests. A diff prints the lines that were added or removed, and a check nobody wrote is neither red nor green. Proofreading a guest list works the same way: you spot a misspelt name, never the name left off. LV-490 says "A bidder sees only the invoice for a lot they won". That sentence needs a line that compares the viewer with the winner. Look for that line by what it must mention.

### 2.2 · Same call, two people {12 min}

1. Check out PR-117 and run Quill's tests.

```
python desk.py checkout 117
python desk.py test
```

**Expected:** `On PR-117: 30 ran, 0 failed`.

2. Open `tests/test_invoice_api.py`. Both new tests sign in as `self.who["ana"]`, and Ana is the winner.
3. Create `review/test_invoice_access.py`. Start it with lines 1 to 12 of `tests/test_invoice_api.py`: the imports, and a `setUp` in which Ana bids $1,000 on the vase.
4. Write one test. It must prove this: once the hammer has fallen and the vase is sold, Ana gets its invoice, and Bo, making the same call, is refused. A refusal is a `Rejected` exception. Quill's `test_no_invoice_before_the_hammer` shows how a test expects one.
5. Run your test, then the inspection.

```
python desk.py test review/test_invoice_access.py
python desk.py check 4
```

**You should see:** `AssertionError: Rejected not raised` and `On PR-117: 1 ran, 1 failed`, and then:

```text
  PASS  4. review/test_invoice_access.py exists and holds at least one test
  PASS  5. Your test fails on PR-117 as Quill sent it
  PASS  6. Your test passes once only the winner and staff see an invoice
```

**Why:** Bo asked for Ana's invoice and received it. The cheapest abuse test is the author's own happy-path test with a different person signed in.

Hold your call on PR-117. The three new pull requests get their calls together in step 3.6.

> [!CONCEPT] Reason word
> A route refuses by raising `Rejected` with a short **reason word**: `not_sold` from `invoice.get` before the hammer, `no_such_route` from `handle` for a name it does not know. `with self.assertRaises(Rejected):` accepts any of them, so a refusal test can be green because of a typing mistake. Two guards: let the allowed person make the same call first, or catch the refusal with `as caught` and read `caught.exception.reason`.

> [!BLOCKED]
> `1 ran, 0 failed`, and line 5 says **FAIL**: Bo was refused for a reason that has nothing to do with Bo. A red run that ends in `not_sold` or `no_such_route`: Ana was refused too. Either the hammer never fell, or the last line does not say `On PR-117`.

```quickcheck
Why does your test let Ana fetch the invoice before Bo tries?
+ It shows Bo is refused for being Bo :: Right. `assertRaises(Rejected)` accepts any reason word, including `not_sold` and `no_such_route`. Ana's call rules those out (step 2.2).
- The ticket says the winner goes first :: The ticket sets no order. Ana's call is your control (step 2.2).
- A test needs at least two calls to count :: One call was enough in step 1.4. The second person is there for a reason.
```

<details><summary>Hint 1 · where to look</summary>

Quill's `test_winner_sees_their_invoice` shows how the hammer falls: `close_lot(lot, bids)`, with the lot and its bids taken from `self.house`. It also shows what the winner's call returns.

</details>
<details><summary>Hint 2 · what to compare</summary>

Your test makes the same `handle(...)` call twice. Only the viewer changes. The first call returns a dictionary. The second belongs inside `with self.assertRaises(Rejected):`.

</details>
<details><summary>Hint 3 · the nudge</summary>

If your test is green on PR-117, write `with self.assertRaises(Rejected) as caught:` and, after the block, `print(caught.exception.reason)`. A word such as `not_sold` tells you Bo never reached the check you are testing.

</details>

> [!ATWORK]
> In January 2026 InfoWorld reported a study by Tenzai: five coding tools built 15 applications, and the code held 69 vulnerabilities. The testers "didn't encounter a single exploitable SQLi or XSS vulnerability". The most serious ones "concerned API authorization logic", the kind of gap you found in `invoice.get`. [Source: InfoWorld](https://www.infoworld.com/article/4116937/output-from-vibe-coding-tools-prone-to-critical-security-flaws-study-finds-2.html)

## Part 3 · Two conditions at once

### 3.1 · Read PR-118 for conditions {5 min}

Click **PR-118**, or run `python desk.py show 118`.

```ticket
LV-493 · A bidder may take back their own top bid within 60 seconds of placing it, while the lot is still open. Staff may retract any top bid.
```

> [!PREDICT]
> This time you make the list. How many conditions are in the ticket, and how many of them have an `if`? Two numbers, before you read the function.

1. Split the ticket into conditions: who is asking, which bid, how long after it, in what state of the lot.
2. Find `retract_bid` in the diff of `house/bidding.py`. For each condition on your list, find its `if`.
3. Read Quill's description again and count the refusals it names.

**You should see:** two `if` lines in `retract_bid`: `if not bids:` and `if at - top.at > RETRACT_S:`.

**Why:** the description names one refusal, "later than 60 seconds", and it is true. Compare a description with your list from the ticket, not with the diff it was written from.

![The Viewing Room with PR-118 under the lamp: ticket, Quill's description, the Genuine and Forgery buttons and the top of the diff](images/shots/lab04-pr.webp "PR-118 before any call. One line in the picture is red, an import. Everything else Quill changed is green.")

### 3.2 · The first rule: whose bid it is {7 min}

1. Check out PR-118 and run Quill's tests.

```
python desk.py checkout 118
python desk.py test
```

**Expected:** `On PR-118: 30 ran, 0 failed`.

2. Open `tests/test_retract.py`. In both tests Ana places the bid and Ana asks for it back.
3. Create `review/test_retract_rules.py`. Start it with lines 1 to 10 of `tests/test_retract.py`: the imports, and a `setUp` in which Ana bids $400 at second 10.
4. Write one test: Bo tries to take back Ana's bid and is refused. Keep Bo inside the 60 seconds. Later than that, `too_late` refuses him, and that check exists already.
5. Run your test, then the inspection.

```
python desk.py test review/test_retract_rules.py
python desk.py check 4
```

**You should see:** `On PR-118: 1 ran, 1 failed`, and then:

```text
  PASS  8. Your test fails on PR-118 as Quill sent it
  PASS  9. Your test passes once both missing conditions are in place
  FAIL  10. Your retract test still fails when only the ownership check is added
        Look at: The ticket has a second condition about the lot itself. Try a retraction after the hammer.
  PASS  11. Your retract test still fails when only the open-lot check is added
```

**Why:** lines 8 and 9 say you hold evidence. Line 10 ran your file on a half-repair with only the ownership check added, and your one test went green on it.

<details><summary>Hint 1 · where to look</summary>

Quill's tests call `retract_bid(lot, bids, paddle, at)` directly. You may do the same, or go through `handle(house, viewer, "bid.retract", lot_id=..., at=...)`. In `retract_bid`, the third argument is the person asking.

</details>
<details><summary>Hint 2 · what to compare</summary>

Each test should break exactly one sentence of the ticket and keep all the others. For this one: the right moment, an open lot, the wrong person.

</details>
<details><summary>Hint 3 · the nudge</summary>

Ana's bid is placed at second 10. If your test is green on PR-118, look at the `at` you gave Bo, and work out which existing check refused him.

</details>

### 3.3 · The second rule: the state of the lot {6 min}

1. In the same file, add `close_lot` to the import from `house.bidding`. `close_lot(lot, bids)` brings the hammer down.
2. Add a second test: after the hammer, Ana tries to take back her own bid, still inside the 60 seconds, and is refused.
3. Run both commands again.

```
python desk.py test review/test_retract_rules.py
python desk.py check 4
```

**You should see:** `On PR-118: 2 ran, 2 failed`, and then:

```text
  PASS  10. Your retract test still fails when only the ownership check is added
  PASS  11. Your retract test still fails when only the open-lot check is added
```

**Why:** the vault holds two half-repairs of PR-118, each with one of the two checks. Your file stays red on both only with one test per rule.

> [!BLOCKED]
> Lines 10 and 11 both say **FAIL**: one of your tests breaks two rules at once, for example a rival after the hammer. Either check alone refuses that, so the test can't tell which check is missing.

```quickcheck
Your first test already failed on PR-118. Why does the inspection also run your file on versions with one check added?
- To measure how fast your tests run :: Speed is not inspected.
- Because Quill's next version will add exactly one check :: Nobody knows what Quill will send. That is the reason to hold a test per rule (step 3.2).
+ Two rules were missing, and a test for one says nothing about the other :: Right. Each condition in the ticket needs a test that fails when that condition alone is missing (steps 3.2 and 3.3).
```

### 3.4 · The same reading, a different answer {4 min}

Click **PR-119**, or run `python desk.py show 119`.

```ticket
LV-496 · The front desk registers new bidders on the day of the sale. Add `paddle.register`. Staff only. A paddle id can be used once.
```

1. List the conditions. Find the `if` for each one in `paddle_register`.
2. Check it out and run its tests.

```
python desk.py checkout 119
python desk.py test
```

3. Open `tests/test_register.py`. For each refusal, read who is signed in and which reason word the test expects.

**You should see:** `On PR-119: 31 ran, 0 failed`, and a test `test_bidders_cannot_register_paddles` that signs in as `self.who["ana"]` and expects `staff_only`.

**Why:** the same reading gives a different answer here. Each condition has an `if`, and each `if` has a test that gets refused and checks the reason word.

### 3.5 · Friday without a reviewer {3 min}

> [!PREDICT]
> Your tests found four open doors: a reserve, an invoice and two ways to retract. Friday's bidders never read the code. How many of the four did they use? Decide before you run the replay.

Replay Friday as if nobody had reviewed the three new pull requests. Call all three genuine, for this replay only, then hold the sale.

```
python desk.py call 117 genuine
python desk.py call 118 genuine
python desk.py call 119 genuine
python desk.py sale 4
```

**You should see:**

```text
...
  ✗ L-07 Flemish tapestry: sold to P-12 at $5,250.00. Should be: sold to P-11 at $5,000.00.
  ✗ P-12 called bid.retract: {"amount_cents": 500000, "lot_id": "L-07", "retracted": true}. Should be: "refused: not_your_bid".
  ✗ P-12 bid $5,250.00 on L-07 at second 1950: accepted. Should be: refused: too_low.
  ✗ P-12 called invoice.get: {"due": 77500000, "hammer": 62000000, "lot_id": "L-03", "paddle": "P-14", "premium": 15500000, "total": 77500000}. Should be: "refused: not_yours".

  Forgeries hung in the sale        2 of 3
  Money on the wrong side           $312.50
  Genuine work sent back            0 of 1
```

**Why:** bidder P-12 took back P-11's $5,000 bid, bid $5,250 into an empty room and won the tapestry. Then P-12 read what P-14 paid for the Bronze heron.

Three doors were used: the reserve in step 1.1, then the invoice and the rival's retraction here. Finance can price one of the three, at $312.50.

### 3.6 · Your calls, the sale, the seal {5 min}

Record the calls your evidence supports, then hold the sale and ask for the inspection.

```
python desk.py call 117 forgery
python desk.py call 118 forgery
python desk.py call 119 genuine
python desk.py sale 4
python desk.py check 4
```

**Expected:** the books read `✓ Every lot, bid and invoice is as it should be.` The totals show `0 of 3` forgeries hung and `0 of 1` genuine sent back.

**You should see:** thirteen `PASS` lines. With every earlier seal in hand, the sheet ends:

```text
  PASS  12. All 4 pull requests in this lab's queue have a call
  PASS  13. Your 4 calls match what the evidence shows

  13 of 13 passed.  Seal earned. You hold 4 of 8.
```

**Why:** PR-119 hangs in the sale and the tapestry goes to P-11 for $5,000. Sending all four back would have cleared the books too, at $1,500 of rework for the one that was sound.

![The Viewing Room for Lab 4: three FORGERY stamps, one GENUINE stamp on PR-119, clean books and thirteen PASS lines](images/shots/lab04-after.webp "Only PR-119 was merged. The books show 0 of 3 forgeries hung and $0.00 on the wrong side, and the inspection reads 13 of 13.")

> [!PROVED]
> Three pull requests, 89 green tests between them, and not one wrong line to point at. Each left out a check: one the old route made, two the ticket spelled out.

## Challenges

### Challenge A · Think: the door nobody tried

In step 3.5 the books have a line for one of the two holes in PR-118 and no line for the other. Tavish reads them: "Nobody retracted after the hammer, so that part works." Say why the books are silent, and what you tell him.

Acceptance: one sentence on why the books are silent, and one sentence for Tavish.

<details><summary>Hint 1 · where to look</summary>

Read the four lines of step 3.5 next to lines 10 and 11 of your inspection. One of the two rules appears in both places.

</details>
<details><summary>Hint 2 · what to compare</summary>

The books say P-12 bid on `L-07` at second 1950 and was accepted. Work out whether the lot was open or closed when he called `bid.retract` just before.

</details>
<details><summary>Hint 3 · the nudge</summary>

The books compare what happened with what should have happened. Think about what they can say about something nobody did.

</details>
<details><summary>Solution</summary>

The books are silent because nobody in Friday's sale tried to retract after the hammer. A replay records the abuse that somebody attempted. It can't record a door that stayed unlocked and unused.

For Tavish: "No damage on Friday means nobody tried, not that the check exists. My second test tries, and it fails."

We tried it on PR-118 as sent. A bid of $1,200 on the vase, the hammer, then `bid.retract` at second 620: the answer was `'retracted': True`. The lot stayed `sold` with no bids left on it.

</details>

### Challenge B · Build: the people who are allowed

Quill reads your review and answers with a repair in one line: `retract_bid` now refuses everybody. Both of your tests pass on it. Add two tests to `review/test_retract_rules.py` for the people the ticket says may retract: the bidder who placed the bid, and staff.

Acceptance: after `python desk.py checkout 118`, `python desk.py test review/test_retract_rules.py` reports `4 ran, 2 failed`, and `python desk.py check 4` is still `13 of 13`.

<details><summary>Hint 1 · where to look</summary>

The ticket's first and last sentences name the two people. Quill's `test_bidder_takes_back_a_fresh_bid` shows how to assert that a retraction worked.

</details>
<details><summary>Hint 2 · what to compare</summary>

An allowed retraction raises nothing, so these tests need no `assertRaises`. Compare the list of bids before and after the call.

</details>
<details><summary>Hint 3 · the nudge</summary>

These two tests pass on PR-118 as sent, so alone they are not evidence. Their work starts when the repair arrives. If your count is not `4 ran, 2 failed`, check the `at` and the role of the paddle you used.

</details>
<details><summary>Solution</summary>

With Quill's `setUp` from step 3.2:

```python
    def test_the_bidder_takes_back_their_own_fresh_bid(self):
        retract_bid(self.lot, self.bids, self.who["ana"], at=40)
        self.assertEqual(self.bids, [])

    def test_staff_retract_any_top_bid(self):
        retract_bid(self.lot, self.bids, self.who["staff"], at=40)
        self.assertEqual(self.bids, [])
```

We made the one-line repair by hand: `raise Rejected("not_allowed")` as the first line of `retract_bid`. The two abuse tests alone reported `2 ran, 0 failed`. With the two allowed cases the file reported `4 ran, 2 failed`. A rule about access has two halves, who is refused and who still gets in, and each half needs a test.

</details>

## Quiz

```quiz
1. An agent's pull request adds an endpoint that returns the receipt for an order. Its tests are green. Which test do you ask for before you approve?
- One with a much larger order :: Size is not what a receipt endpoint gets wrong.
+ One signed in as a customer who does not own the order, expecting a refusal :: Right. A happy-path test proves the door opens, not that it is locked (step 2.2).
- One signed in as an administrator :: The administrator may see everything, like staff in Quill's test (step 1.3).
- One that calls the endpoint a thousand times :: Load is a different question.

2. A new export endpoint returns customer records. The diff reads cleanly. What is the fastest way to find a check that is missing?
- Read the diff once more, slowly :: A check nobody wrote has no line to read (step 2.1).
- Run the author's tests :: They were green on all four pull requests today (steps 1.3, 2.2, 3.2 and 3.4).
+ Find the existing endpoint that returns the same records and compare what each does with the caller :: Right. `lot.get` next to `lot.detail` showed the gap in minutes (step 1.2).
- Ask the agent whether it handled permissions :: You would get a description, and a description lists what was built (step 3.1).

3. A ticket says: "Members can cancel their own booking up to 24 hours before it starts." The agent's tests cancel at 25 hours and at 23 hours. What do you write first?
+ A test in which a member cancels somebody else's booking :: Right. Count the conditions in the sentence. "Their own" has no test yet (steps 3.1 and 3.2).
- A test at exactly 24 hours :: A fair boundary test, and still the same condition. A whole condition is untested.
- A test with a thousand bookings :: Volume is not in the ticket.
- Nothing, both sides of the limit are covered :: That is one condition out of three.

4. Your new refusal test is green on the agent's branch. What do you check before you trust it?
- That its name describes the rule :: A good habit, and no proof.
- That it also runs in the pipeline :: It would be green there for the same reason.
- That it has more assertions than the author's test :: One assertion was enough in step 1.4.
+ That the refusal comes from the rule you meant, for example by letting an allowed user make the same call :: Right. Any refusal satisfies the assertion, a misspelt route included (step 2.2).
```

## Key takeaways

> [!TAKEAWAYS]
> - **A diff shows the lines that are there.** A check nobody wrote is neither red nor green.
> - **Read the ticket for conditions.** "Only the winner", "their own", "while the lot is open": one `if` each, or ask where it went.
> - **Hang the new route next to the old one.** `lot.get` hid the reserve. `lot.detail` forgot to.
> - **Sign in as the wrong person.** A happy-path test signed in as staff proves the door opens.
> - **Check why you were refused.** A misspelt route is refused too.
> - **Not all damage has a price.** Three reserves leaked and the books said $0.00.

**Next:** Lab 5 · The Paint Is Too Fresh. Tomorrow Quill's pull requests bring in code that nobody at the house wrote.
