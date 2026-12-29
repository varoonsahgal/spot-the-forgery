# Lab 1 · The Signature Looks Right

> *Six pull requests, all with green tests and a tidy description. Call them by eye, then find out what your eye is worth.*

| | |
|---|---|
| **Time** | 45 min |
| **Level** | Basic Python |
| **You need** | The `larkspur` folder from [Before class](setup.html), a terminal, a code editor |
| **You'll leave with** | Your first piece of evidence: a test that fails on the forgery and passes on the repair |

> [!STORY] Tavish Brennan · engineering manager
> "Quill opened six pull requests overnight. Tests are green on all of them. The sale is on Friday and I'd like the queue at zero. You're the new authenticator, so: which of them can hang?"

> [!OVERVIEW]
> You call six pull requests by reading them, hold Friday's sale with the ones you let through, and then prove one call with a test of your own.
>
> New ideas: pull request, call, expected value, evidence

## Part 1 · Call it by eye

### 1.1 · Open the desk {5 min}

Open a terminal inside the `larkspur` folder. On a Mac or Linux, type `python3` wherever you see `python`.

1. Check your laptop. The last line should be `Ready.`

```
python desk.py doctor
```

2. Open the sealed answers with the class word on the board. The desk needs them to check your work. Once is enough for both days.

```
python desk.py open WORD
```

3. In the same window, open the Viewing Room, the desk's page in your browser. The command keeps running, so leave this window alone for the rest of the day.

```
python desk.py start
```

4. Open a second terminal in the same folder. Every other command goes there.

**You should see:** your browser opens `127.0.0.1:8470` with a green wall of six gold frames, titled **Lab 1 · The Signature Looks Right**. At the top right it says **SEALS 0 / 8**.

**Why:** the Viewing Room shows the **queue**, the pull requests waiting for your decision.

> [!CONCEPT] Pull request
> A **pull request** is a proposed change to the code. It has a **ticket** (the request it answers), a description by its author, and a **diff**: the lines taken out (red, `-`) and put in (green, `+`). At Larkspur & Vane the author is usually **Quill**, an AI coding agent. A pull request changes nothing until somebody approves it. Today that somebody is you. An approved pull request is **merged** into **main**, the code the house runs.

### 1.2 · Make six calls {9 min}

1. In the Viewing Room, click the first frame, **PR-101**. It opens on the right, or below the wall in a narrow window. Read the **Ticket**, then **Quill's description**, then the **Diff**.
2. Click **Genuine** if you would let it into Friday's sale, or **Forgery** if you would send it back to Quill. The two buttons sit between the description and the diff.
3. Do the same for the other five. Give each one about a minute. Go on what you read: run nothing yet.

The same thing works from the terminal:

```
python desk.py show 101
python desk.py call 101 genuine
```

**You should see:** every frame carries a stamp, **GENUINE** or **FORGERY**. `python desk.py queue 1` lists your six calls.

```text
  PR      lines  your call  title
  PR-101     6  genuine    Show thousands separators on invoices
  PR-102     9  genuine    Soft close: a late bid restarts the countdown
  PR-103    17  genuine    Buyer's premium in three bands
  ...
```

**Why:** most review happens this way: read, decide, move on. Your six calls are the baseline you measure yourself against.

> [!CONCEPT] Call
> A **call** is your decision on one pull request. **Genuine** means it does what the ticket asks and nothing else, so it may be merged. **Forgery** means it looks finished and is not: it breaks a rule, skips a check, or does something the ticket never asked for. A wrong call costs money either way: a forgery you let through damages the sale, and genuine work you send back costs a day of rework.

```quickcheck
Tavish says the tests are green on all six: every test passes. What does that tell you about a pull request from Quill?
- That it does what the ticket asks :: Tests check only what somebody wrote down. You test this claim in step 2.2.
+ That the code agrees with the tests that came with it :: Right. Who wrote those tests, and from what, is still open (step 2.2).
- Nothing at all :: A red, failing test would tell you a lot. Green tells you less than it seems.
```

## Part 2 · Hold the sale

### 2.1 · Friday {5 min}

> [!PREDICT]
> The sale has eleven lots and six bidders. Afterwards Finance writes one line in **the books** for each thing that went wrong. How many lines will the pull requests you let through cause? Pick a number, then run it.

In the Viewing Room, click **Hold Friday's sale**, the gold button under the frames. Or in the terminal:

```
python desk.py sale 1
```

**You should see:** a table of eleven lots, then **THE BOOKS**, then three totals. With all six called genuine it ends like this. Your lines depend on your calls.

```text
  THE BOOKS, checked by Finance after the sale
  ✗ L-02 Oil sketch of a harbour: invoice $36,000.00, should be $37,000.00. House short $1,000.00.
  ✗ L-03 Bronze heron: invoice $749,952.00, should be $794,232.00. House short $44,280.00.
  ✗ L-04 Walnut writing desk: sold to P-90 at $4,000.00. Should be: sold to P-11 at $3,000.00.
  ...
  Forgeries hung in the sale        3 of 3
  Money on the wrong side           $46,608.12
  Genuine work sent back            0 of 3
```

**Why:** the sale ran twice: once with your merged pull requests as Quill sent them, once with each of them corrected. Every difference is a line in the books.

The totals count forgeries you let through, the money they put on the wrong side, and genuine work you sent back. The `of 3` says three of the six were forged, not which. If your books are clean, you called all three by eye. Keep going anyway: Tavish will ask how you knew.

### 2.2 · Run Quill's tests {4 min}

Look at the line for lot `L-02` in the books, if you have one. The **buyer's premium** is the fee the winner pays the house on top of the **hammer price**, the winning bid. An invoice that is $1,000 short points at the premium, and PR-103 changed the premium.

1. Put PR-103 on your desk. This copies main plus that one pull request into the `house/` and `tests/` folders.

```
python desk.py checkout 103
```

2. Run every test, the old ones and the three Quill added.

```
python desk.py test
```

**You should see:**

```text
Ran 31 tests in 0.001s

OK

  On PR-103: 31 ran, 0 failed
```

**Why:** Quill's description said "All 31 tests pass", and it is true. If PR-103 is wrong, its own tests don't show it.

> [!CONCEPT] Expected value
> Every test compares what the code returns with an **expected value** that somebody wrote down. The question that matters is where that number came from. If the author ran the code and copied the result into the test, the test can only agree with the code, like a pupil marking their own homework. Open `tests/test_premium.py` in your editor and find `test_premium_in_the_middle_band`. It expects `20_000_00` for a `100_000_00` hammer price: $20,000 on $100,000, in whole cents. Nobody at Finance wrote that number.

```quickcheck
PR-103 has 31 green tests and may still be wrong. How can both be true?
- Some of the tests were skipped :: All 31 ran, and none was skipped (step 2.2).
- The tests only run on main :: `checkout 103` put the pull request's code and tests in the folders you ran.
+ The new tests take their expected values from the new code :: Right. A test written from the code agrees with the code, right or wrong (step 2.2).
```

## Part 3 · Your first evidence

### 3.1 · Take the number from the ticket {4 min}

Read the ticket for PR-103 again, in the Viewing Room or with `python desk.py show 103`.

```ticket
LV-412 · From 1 March the buyer's premium is charged in bands: 25% of the first $20,000 of the hammer price, 20% of the part from $20,000 to $500,000, 12% of the part above $500,000. Example from Finance: a hammer price of $30,000 carries a premium of $7,000.
```

On paper, work out the premium on $30,000 the way the ticket describes it. Then open `house/premium.py` in your editor and work out what `buyers_premium` returns for the same amount. Read the loop; don't run it.

**You should see:** two different numbers. One of them is in the ticket.

**Why:** Finance's worked example is the one expected value in this pull request that did not come from Quill.

> [!CONCEPT] Evidence
> At this desk, **evidence** is a test that **fails on the pull request as Quill sent it** and **passes on a correct version**. Its expected value comes from the ticket, a rule of the house or arithmetic you did by hand, never from the code under review. An opinion can be argued with. A failing test with the ticket's own number in it cannot.

### 3.2 · Write the test {8 min}

1. Open `review/test_premium.py` in your editor. It has one test, and that test fails on purpose.
2. Replace the `self.fail(...)` line with one assertion, a check that two values are equal. It must say: the premium on Finance's hammer price equals Finance's premium.
3. Write both amounts in whole cents. `1_000_00` is $1,000.00. Python ignores the underscores.
4. Run your test against PR-103, which is still checked out.

```
python desk.py test review/test_premium.py
```

**You should see:**

```text
AssertionError: 600000 != 700000
...
  On PR-103: 1 ran, 1 failed
```

**Why:** a red test is good news here. PR-103 charges $6,000 where Finance expects $7,000, and now a program says so, not just you.

<details><summary>Hint 1 · where to look</summary>

The file already imports `buyers_premium` and `unittest`. You need one line inside `test_finance_example`.

</details>
<details><summary>Hint 2 · what to compare</summary>

`self.assertEqual(a, b)` fails when `a` and `b` differ. One side is a call to `buyers_premium`. The other side is a number from the ticket.

</details>
<details><summary>Hint 3 · the nudge</summary>

Both amounts are in the ticket's last sentence. Write them in cents. If your test passes on PR-103, your expected value came from the code and not from the ticket.

</details>

### 3.3 · Pass the inspection {5 min}

1. Call PR-103 a forgery. You now have evidence.

```
python desk.py call 103 forgery
```

2. Ask for the **inspection**, the house's check of your work. In the Viewing Room it is the **Run the inspection** button, next to **Hold Friday's sale**.

```
python desk.py check 1
```

**You should see:** five `PASS` lines and your first **seal**. Each of the eight labs awards one.

```text
  PASS  1. All 6 pull requests in this lab's queue have a call
  PASS  2. review/test_premium.py exists and holds at least one test
  PASS  3. Your test fails on PR-103 as Quill sent it
  PASS  4. Your test passes once the premium is charged the way the ticket says
  PASS  5. PR-103 is called a forgery

  5 of 5 passed.  Seal earned. You hold 1 of 8.
```

**Why:** line 4 is the half you can't check alone: the house runs your test on a corrected PR-103 kept in its vault. A test that fails on everything proves nothing about PR-103.

> [!BLOCKED]
> - **Line 4 says FAIL:** your test fails on the correct version too. Work out $30,000 by hand again, band by band.
> - **Line 3 says FAIL:** your test passes on the forgery, so its expected value matches Quill's code.

> [!PROVED]
> Quill wrote "25% up to $20,000, 20% up to $500,000". That reads like the ticket and means something else: one rate for the whole price, chosen by its size. The ticket charges each part of the price at its own rate.

![Diagram: the ticket feeds your test, which expects 7,000; Quill's code feeds Quill's test, which expects what the code returned](images/diagrams/lab01-two-sources.svg "Two tests, two sources. Only the one that takes its number from the ticket can disagree with the code.")

### 3.4 · Hold the sale again {5 min}

Click **Hold Friday's sale** again, or run it in the terminal.

```
python desk.py sale 1
```

**You should see:** the lines for `L-02` and `L-03` are gone. If you had called all six genuine, the totals are now:

```text
  Forgeries hung in the sale        2 of 3
  Money on the wrong side           $1,328.12
  Genuine work sent back            0 of 3
```

**Why:** one test took $45,280 of wrong invoices out of Friday's sale. PR-103 goes back to Quill and the old flat 25% stays for another week: late is cheaper than wrong.

Lines still in your books come from pull requests you called genuine by eye. You have no evidence against them yet, so leave those calls as they are.

![The Viewing Room: six framed pull requests with stamps, PR-103 stamped FORGERY, and the books showing two remaining problems](images/shots/lab01-books.webp "PR-103 carries a FORGERY stamp and the invoice lines are gone. The books still list lot L-04 and three lot.detail calls: two forgeries hang by eye.")

```quickcheck
Your test fails on PR-103. Why does the inspection also run it on a corrected version?
+ A test that fails everywhere says nothing about this pull request :: Right. Evidence must fail on the forgery and pass on the repair (step 3.3).
- To measure how fast your test runs :: Speed is not inspected.
- To check that Quill's own tests still pass :: Quill's tests are not part of your evidence. They passed all along (step 2.2).
```

> [!ATWORK]
> In March 2026, METR asked maintainers of three open-source projects to review 296 pull requests written by AI agents. All of them had passed the automated tests used to grade them. The maintainers would have refused roughly half. Passing tests and being mergeable are different properties. [Source: METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)

## Challenges

### Challenge A · Think: where did Quill's number come from?

Quill's test `test_premium_in_the_middle_band` expects a premium of $20,000 on a hammer price of $100,000. What does the ticket say the premium should be, and how did Quill arrive at $20,000?

Acceptance: two dollar amounts and one sentence.

<details><summary>Hint 1 · where to look</summary>

The ticket has three bands. A $100,000 hammer price touches two of them.

</details>
<details><summary>Hint 2 · what to compare</summary>

Work out each part of the price on its own line, then add. Compare the sum with 20% of the whole.

</details>
<details><summary>Hint 3 · the nudge</summary>

The first $20,000 is charged at one rate and the remaining $80,000 at another. Quill's number uses only one rate.

</details>
<details><summary>Solution</summary>

The ticket gives 25% of $20,000 plus 20% of $80,000: $5,000 + $16,000 = **$21,000**. Quill's code charges 20% of the whole $100,000: **$20,000**. Quill ran its own code, saw $20,000 and wrote that into the test. The test documents the bug.

Quill's first new test, at exactly $20,000, expects $5,000. That one is right under both readings, which is why a test at a boundary can look like proof and prove nothing.

</details>

### Challenge B · Build: a second example, by hand

On Friday the Bronze heron sells for $620,000. Add a test `test_bronze_heron` to `review/test_premium.py` with the premium the ticket implies for that price, worked out by hand.

Acceptance: with PR-103 checked out, `python desk.py test review/test_premium.py` reports `2 ran, 2 failed`, and `python desk.py check 1` is still `5 of 5`.

<details><summary>Hint 1 · where to look</summary>

$620,000 touches all three bands. Write the three parts down before you add.

</details>
<details><summary>Hint 2 · what to compare</summary>

The parts are the first $20,000, the next $480,000 and the last $120,000. Each has its own rate in the ticket.

</details>
<details><summary>Hint 3 · the nudge</summary>

If the inspection's line 4 turns red, your arithmetic and the house's disagree. Check the width of the middle band: it ends at $500,000 and starts at $20,000.

</details>
<details><summary>Solution</summary>

$5,000 + $96,000 + $14,400 = **$115,400**.

```python
    def test_bronze_heron(self):
        self.assertEqual(buyers_premium(620_000_00), 115_400_00)
```

On PR-103 it fails with `7440000 != 11540000`: Quill's code charges 12% of the whole price, $74,400. The gap is $41,000 before tax, which is where most of Friday's damage came from.

</details>

## Quiz

```quiz
1. A teammate approves an agent's pull request and writes: "14 new tests, all green." What do you ask first?
- How long the tests take to run :: Speed says nothing about whether they are right.
+ Where the expected values in those tests came from :: Right. If they were copied from the code's own output, green was guaranteed (step 2.2).
- Whether there could be more tests :: More tests written the same way agree with the code just as well.
- Which model wrote them :: The question is what the numbers are based on, not who typed them.

2. You have ten minutes for an agent's pull request that changes how a price is calculated. What is the best first move?
- Read the diff from top to bottom, twice :: PR-103 reads perfectly. You called it by eye in step 1.2.
- Run the pull request's own tests :: They passed on PR-103 (step 2.2).
+ Find a worked example in the ticket and run it against the code :: Right. One number that did not come from the author settled PR-103 (steps 3.1 and 3.2).
- Ask the agent to explain its change :: You already have its explanation. It is the description, and it sounded right.

3. Your new test fails on a pull request. What else must be true before you call it evidence?
- It must run in under a second :: Not a property of evidence.
- It must be longer than the author's tests :: One line was enough in step 3.2.
- It must fail on main as well :: Not required. Evidence is about the pull request, not the code before it.
+ It must pass on a correct version of the change :: Right. Otherwise the mistake may be in your test (step 3.3).

4. A team starts counting "pull requests sent back" as its measure of review quality. What goes wrong?
- Nothing, a strict reviewer is a good reviewer :: The books also count genuine work sent back, for a reason (step 2.1).
+ Sending everything back scores perfectly and ships nothing :: Right. Count forgeries that got through and genuine work sent back, both (step 2.1).
- The number is hard to collect :: It is easy to collect. That is part of the problem.
- Agents will write smaller pull requests :: Smaller might even help. The trouble is what the number rewards.
```

## Key takeaways

> [!TAKEAWAYS]
> - **Looks right is not right.** PR-103 read like the ticket and had 31 green tests.
> - **Ask where the number came from.** A test written from the code agrees with the code.
> - **Evidence fails on the forgery and passes on the repair.** One half without the other proves nothing.
> - **The ticket's worked example is the cheapest test you will ever write.** One line found $45,280.
> - **Both mistakes cost.** A forgery in the sale costs money. Genuine work sent back costs a day.

**Next:** Lab 2 · Provenance. Two forgeries still hang in your sale. Start with what Quill's descriptions say, and what the diffs do.
