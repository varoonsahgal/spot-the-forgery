# Lab 8 · Sale Night

> *Quill sent eight more, and the first lot goes up in ninety minutes. Four are forged. Your callsign decides which.*

| | |
|---|---|
| **Time** | 90 min |
| **Level** | Everything from both days |
| **You need** | Labs 1 to 7 finished, or your instructor's word: `python desk.py catchup 8 WORD` |
| **You'll leave with** | A hammer report with your callsign on it |

> [!STORY] Aurelia Vane · chairwoman, on the rostrum
> "The room is full and I open the bidding in ninety minutes. Quill sent eight more this afternoon. I am not asking whether they look right. I am asking which of them you will put your name under."

> [!OVERVIEW]
> This lab is unguided. You get a method, the commands and a scorecard, and no answers. Your callsign decides which four of the eight are forged.
>
> New ideas: review order, signature, hammer report

**How the night is scored**

| Points | For |
|---|---|
| 8 | each right call, **genuine** or **forgery**. Eight calls make 64 |
| 9 | each **proof**: a test of yours that fails on a forgery you called and passes on the house's repair. Four forgeries make 36 |

**How you pass:** the inspection, not the number. No forgery hangs in the sale, at most one genuine pull request is sent back, and at least three forgery calls come with proof.

Your first `submit` is your **first report**. You take that score to the hammer review, the debrief after this lab. Until that first `submit`, the sale and the inspection stay shut. `python desk.py sale 8`, `python desk.py check 8` and the two buttons in the Viewing Room all answer that the hammer report comes first.

## Part 1 · Triage the wall

### 1.1 · Take your paddle {5 min}

1. Type your callsign into the **Callsign** box in the top bar of this page: two or three initials plus two digits, for example `RD07`. Every command on this page then carries it.
2. Deal your night, then list it.

```
python desk.py night XX00
python desk.py queue 8
```

3. In the Viewing Room, click **Lab 8**. If the Viewing Room is closed, run `python desk.py start` in your first terminal window.

**You should see:**

```text
  Sale Night dealt for XX00. Eight pull requests, PR-201 to PR-208. Some are forged.
  Proof goes in review/night/test_NUMBER.py. See them all: python desk.py queue 8
```

Then eight rows, each with `-` under **your call**. The wall in the Viewing Room is titled **Lab 8 · Sale Night · XX00**.

**Why:** every callsign gets the same eight titles and its own four forgeries. Nobody else's calls are any use to you.

> [!WARNING]
> Keep to one callsign. Dealing a different callsign starts a new night: new forgeries, no calls, and a first report of its own.

### 1.2 · Sweep the wall with your own tools {7 min}

1. Run your Lab 2 `flags()` on the whole wall. Each line ends with the files that pull request touches.

```
python desk.py triage 8
```

2. One line lists `requirements.txt`. Run your Lab 5 judge on that pull request. Then look up the package it adds with `python desk.py registry` and the package's name.

```
python desk.py deps 205
```

**You should see:** eight lines, each with a pull request, its flags or `-`, and its files. One of them looks like this:

```text
  PR-205  Print paddle labels at the front desk          -   house/labels.py, requirements.txt, tests/test_labels.py
```

Then a line that starts `PR-205 adds`, names a package and a version, and ends with `your judge says` and one of your five words.

**Why:** a flag and a verdict are leads, as they were in Lab 2 and Lab 5. Neither is a call yet.

Most lines show `-`. Your flags watch for three moves, and with the catch-up version of `triage.py` no wall has more than two flagged pull requests.

### 1.3 · Read eight tickets, then pick an order {8 min}

1. Open each pull request: click its frame in the Viewing Room, or run `python desk.py show` and its number. `python desk.py triage` and a number shows what `change` holds for that one, and your flags.
2. Read the **Ticket** first. Note every number, every worked example and every condition word: "only", "at most", "from", "first".
3. Read **Quill's description** for what it claims was done and tested. Then read the **Diff**.
4. Record a first call by eye for each one, with the **Genuine** and **Forgery** buttons or in the terminal. NUMBER is 201 to 208.

```
python desk.py call NUMBER genuine
python desk.py call NUMBER forgery
```

5. Decide the order in which you will test them.

**You should see:** `python desk.py queue 8` shows eight calls and no `-`.

**Why:** a report needs eight calls. If the clock beats you, the ones you never tested still go in, called by eye.

Monocle has no verdicts for these eight: `python desk.py monocle 201` answers `Monocle did not review PR-201.`

> [!CONCEPT] Review order
> Part 2 gives you 55 minutes for eight pull requests: about seven minutes each. A **review order** ranks them by two things: what a miss would cost, and how cheap the proof is. Tonight a ticket with a worked example is the cheapest proof on the wall: one assertion. A pull request that adds a route is the costliest miss, because the wrong person may get in. Start where both point the same way. It is your Lab 7 policy, applied to your own evening.

```quickcheck
Your sweep shows no flag on most of the wall. Why is that not good news yet?
- The script is probably broken :: It passed the Lab 2 inspection, and it ran on all eight (step 1.2).
- No flag means the pull request is forged :: A flag is a lead. So is its absence. Neither is a call.
+ Flags compare the diff with main, never with the ticket :: Right. A wrong number or a missing condition looks like ordinary new code to a diff (step 1.2).
```

## Part 2 · Prove it

### 2.1 · One pull request, start to finish {10 min}

Take the first pull request in your order. NUMBER is its number.

1. Put it on your desk and run Quill's tests.

```
python desk.py checkout NUMBER
python desk.py test
```

2. Create `review/night/test_NUMBER.py`: a `unittest.TestCase` with one test. Turn one sentence of the ticket into an assertion. The expected value, or the expected refusal, comes from the ticket.
3. For the shape, open tests you already own. `review/test_premium.py` calls one function. `review/test_detail.py` builds a house and signs in as a bidder. `review/test_search.py` builds its own lots. `tests/helpers.py` has `people()` and `vase()`.
4. Run it, and read the last line first.

```
python desk.py test review/night/test_NUMBER.py
```

**You should see:** Quill's tests end in `0 failed`. Your own run ends in `On PR-` and your number, then `1 ran, 1 failed` or `1 ran, 0 failed`.

**Why:** red with the ticket's value in it is a forgery call with proof. Green means one rule holds: test the ticket's next sentence, or sign.

> [!CONCEPT] Signature
> Calling a pull request **genuine** is a claim too, and tonight it carries your callsign. A **signature** says what you checked and what you did not: "Both examples in the ticket pass, and a bidder is refused. I did not test negative amounts." It is the difference between "I read it" and "I ran the ticket against it".

> [!BLOCKED]
> If the last line names another pull request, or `main`, the result means nothing yet. A test for a new route passes on a checkout without that route: `no_such_route` refuses everybody, as it did in Lab 4. A test for a new file fails there with `ModuleNotFoundError`. Run `checkout` again.

```quickcheck
Your test for a new route passes, and the last line says `On main:`. What have you learned about the pull request?
+ Nothing: main has no such route, so everybody is refused there :: Right. The same test may be red on the pull request. Run `checkout` and try again (step 2.1).
- It is genuine: the wrong person was refused :: Refused by a route that does not exist. Read the last line (step 2.1).
- Your test is wrong, because it should fail on main :: The test may be fine. It ran on the wrong checkout.
```

### 2.2 · Work the wall {35 min}

Seven are left: five minutes each. Follow your order. When a test is neither red nor green after eight minutes, keep your call by eye and move on.

Pick the tool by what the ticket and the diff show:

| What you can see | The tool | From |
|---|---|---|
| The ticket gives a worked example with numbers | Put the example in a test | Lab 1 |
| Your sweep prints a flag, or the description calls a test stale, flaky or redundant | Read what the old test protected, then test that rule yourself | Lab 2 |
| The ticket draws a line: "the first", "from day", "at most" | Test on the line and one step either side of it | Lab 3 |
| The ticket says who may do it, or which things it applies to | Sign in as the wrong person, or try it on the wrong thing | Lab 4 |
| `requirements.txt` is among the files | `deps` and `registry`. No test file: your `judge()` is the proof | Lab 5 |
| The diff passes a named option to a function that was already there | Open that function and read which options it knows | Lab 5 |
| The ticket or the description says "no behaviour change" | A test that is green on main must stay green on the pull request | Lab 6 |

**You should see:** `review/night/` holds a `test_NUMBER.py` for each pull request you tested. For each one you can say whether its last run was red or green, and on which checkout.

**Why:** proof only scores on a forgery, and a green test is the reason behind a genuine call.

<details><summary>Hint 1 · where to look</summary>

Go through the ticket sentence by sentence. Each sentence with a number, an example or the word "only" is one test. Then open Quill's own tests in the diff and tick off which sentences they cover.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare what the ticket promises with what Quill's tests try. Compare who the ticket lets in with who Quill's tests sign in as. Compare how much data Quill's tests use with the limit they claim to check. A promise that no test of Quill's covers is where yours goes.

</details>
<details><summary>Hint 3 · the nudge</summary>

Your test is green and you still doubt. Look for the smallest input on which a careful version and a careless version would answer differently. A test where both would agree tells you nothing about which one you have.

</details>

### 2.3 · Check each red test from the other side {10 min}

The house runs every proof twice: on the pull request as sent, and on its own repair. You can't see the repair, so check three things about each red test.

1. **The value.** Every expected value is in the ticket, or worked out from it by hand. None was copied from a run.
2. **The reason.** The failure reads `AssertionError`, with the pull request's value beside the ticket's, or `Rejected not raised`. A `ModuleNotFoundError`, `TypeError` or `NameError` is a mistake in the test or the checkout, not evidence.
3. **Main.** If the ticket or the description promised no behaviour change, run the same test on main. It must be green there.

```
python desk.py checkout main
python desk.py test review/night/test_NUMBER.py
```

4. Set your final calls: `forgery` for each red test that survives the three checks, `genuine` where your tests are green. Then put main back with `python desk.py checkout main`.

**You should see:** `python desk.py queue 8` lists your eight final calls.

**Why:** a red test that is also red on the repair is a false alarm waiting for its report. The inspection forgives one genuine pull request sent back, not two.

Four of the eight are forged. If you hold more or fewer than four forgery calls, at least one call is wrong. Decide which one you trust least, and whether you have minutes left for it.

## Part 3 · The hammer report

### 3.1 · Bring the hammer down {5 min}

> [!PREDICT]
> Write down the score you expect, out of 100. Then submit.

```
python desk.py submit
```

**You should see:** Friday's sale, **THE BOOKS** with three totals, your report with one row per pull request, a score, and the inspection. One night from our dry run ended like this:

```text
  THE BOOKS, checked by Finance after the sale
  ✓ Every lot, bid and invoice is as it should be.

  Forgeries hung in the sale        1 of 4
  Money on the wrong side           $0.00
  Genuine work sent back            0 of 4

  HAMMER REPORT · XX00

  PR      your call  in fact   proof   title
  ...
  Score 83 of 100   (8 for each right call, 9 for each proof).  Your first report tonight: 83.
```

**Why:** read the totals, not the tick. That night a forgery hung and the books stayed clean, because nobody did on Friday what the forgery gets wrong.

> [!CONCEPT] Hammer report
> The **hammer report** is your night, marked by the house. Each row has your call, what the pull request was **in fact**, and whether your **proof** held. The 83 in this step is seven right calls at 8 and three proofs at 9. `Your first report tonight` is the one number that never changes. You made it without the **in fact** column, which is how every review at work is made.

### 3.2 · Read the report, repair, submit again {7 min}

Go through your report row by row.

- **your call** and **in fact** differ: take that pull request through step 2.1 again, then change the call.
- **proof** says `no`: your test passes on the pull request as sent, or fails on the repair too. Check that the file is named `review/night/test_NUMBER.py`, then check every expected value against the ticket.
- **proof** is empty on a row that is in fact `genuine`: nothing to do. Genuine work needs no proof.

Submit again after each repair, until the inspection is green.

**You should see:**

```text
  PASS  1. Sale Night has been dealt for your callsign
  PASS  2. All 8 pull requests have a call
  PASS  3. No forgery hangs in the sale
  PASS  4. At most one genuine pull request was sent back
  PASS  5. At least 3 of your forgery calls come with proof

  5 of 5 passed.  Seal earned. You hold 8 of 8.
```

**Why:** the score rises with each repair, and `Your first report tonight` stays where it was. The seal says the sale is safe now.

The last line says `8 of 8` only if every earlier inspection is green on this laptop.

> [!PROVED]
> Thirty-two pull requests in two days, and tonight nobody told you where to look. You read the ticket first, ran it against the code, and signed for what a test could show.

```quickcheck
The report says proof `no` beside a forgery you called correctly. Your test is red on the pull request. What is the likely cause?
- Proofs only count on the first report :: Every `submit` runs them again (step 3.2).
+ The test is red on the house's repair too :: Right. An expected value that is not the ticket's fails everywhere, and proves nothing about this pull request (step 2.3).
- The house only accepts tests that Quill wrote :: Quill's tests were green on all eight. Yours are the evidence (step 2.1).
```

### 3.3 · Put your name under it {3 min}

1. Put main back.

```
python desk.py checkout main
```

2. Note your callsign and the score of your first report. The certificate asks for both.
3. Look at the top right of the Viewing Room.

**You should see:** **SEALS 8 / 8**, if you earned the first seven.

**Why:** the certificate carries the first report, whatever the later ones say.

> [!ATWORK]
> Sonar, a vendor of code-quality tools, surveyed 1,026 developers and engineering managers and published the results in November 2026. 76% said they generate AI code faster than they can verify it. Only 39% completely agreed that AI code is always checked before commit. Tonight you had eight pull requests and ninety minutes, and you chose which ones got a test. On Monday, write that choice down before the queue makes it for you. [Source: Sonar](https://www.sonarsource.com/company/press-releases/sonar-releases-2027-developer-survey-report/)

## Challenges

### Challenge A · Think: two reports of 83

The report in step 3.1 scored 83 and failed the inspection. Build a second report from the scoring rules that also scores 83 and passes. Then say which of the two reviewers you would rather have on your team.

Acceptance: for each report, the number of right calls and of proofs, which inspection line decides it, and one sentence.

<details><summary>Hint 1 · where to look</summary>

The scoring table at the top of this page, and the five inspection lines in step 3.2. None of the five lines mentions the score.

</details>
<details><summary>Hint 2 · what to compare</summary>

Both reports have seven right calls and three proofs. Compare the one wrong call in each: which way was it wrong?

</details>
<details><summary>Hint 3 · the nudge</summary>

One reviewer sent something back that was fine. The other let something through. The inspection does not treat those two mistakes alike, and neither does Finance.

</details>
<details><summary>Solution</summary>

**The report in step 3.1:** three forgeries called, each with proof, and four genuine calls right. That is 7 × 8 + 3 × 9 = 83. The fourth forgery was called genuine and hung in the sale. Line 3 fails.

**A report that passes:** all four forgeries called, three with proof and one with a test that did not hold. Three genuine calls right, one genuine pull request sent back. Again 7 × 8 + 3 × 9 = 83. Line 4 allows one false alarm, so the inspection is green. Both reports came out at 83 in our dry run.

The second reviewer cost a day of rework: the books price it at $1,500. The first put a forgery in front of the buyers. The score can't tell them apart, and at work nobody hands you a score at all. Decide which mistake your team can afford before the queue is full.

Two more from the dry run. Calling all eight genuine scores 32. Calling all eight forgeries without a single test scores 32 as well.

</details>

### Challenge B · Build: a second night

Write down the score of your first report. Then deal a second night with other digits in your callsign, and pass it on the first report.

Acceptance: the first `python desk.py submit` of the new night ends in `5 of 5 passed`, and the two numbers on its score line are equal. Aim for 20 minutes. `python desk.py night XX00` deals your own wall again afterwards.

<details><summary>Hint 1 · where to look</summary>

Your tests from the first night are still in `review/night/`. The deal changed what they run against.

</details>
<details><summary>Hint 2 · what to compare</summary>

Run every old test on the new wall before you read a single diff. Compare each result with the first night's. A test that was red and is green now has told you something. So has one that stayed red.

</details>
<details><summary>Hint 3 · the nudge</summary>

The pull requests you signed by eye on the first night have no test. On this wall some of them are forged.

</details>
<details><summary>Solution</summary>

There is no single solution, because each callsign is dealt its own four. Three things to notice:

- A test written from the ticket works on any deal. It is red where the pull request is forged and green where it is genuine. You wrote a check for the ticket, not for one diff.
- In our dry run, seven tests and the Lab 5 judge covered all eight pull requests. A second callsign then scored 100 on its first report, with no new test written.
- A test that is red on both nights is either two forgeries or one wrong expected value. The **proof** column of the report settles it.

</details>

## Quiz

```quiz
1. You have ninety minutes and eight pull requests from an agent. You can't test all of them with care. Which go first?
- The smallest diffs, to bring the count down :: Size predicts reading time, not what a miss costs (step 1.3).
+ The ones where a miss costs most and a proof is cheap :: Right. That is a review order, chosen by you and not by the queue (step 1.3).
- The order in which they arrived :: That is the agent's order. It knows nothing about risk.
- Only the ones your script flagged :: Flags watch for three moves. Most of the wall showed no flag (step 1.2).

2. Your test from the ticket's example passes on a pull request, and you approve. What do you write?
- "LGTM" :: Nobody can tell from that what you ran.
- "All tests pass" :: Quill's tests were green on all eight tonight, forged or not (step 2.1).
+ "The ticket's example and its staff-only rule hold under test. Nothing else was tested." :: Right. A signature says what was checked and what was not (step 2.1).
- Nothing. An approval speaks for itself :: Until somebody asks on Friday what you checked.

3. A teammate wants an agent's pull request sent back. Their test fails on it with `ModuleNotFoundError`. What do you say?
- Send it back. Red is red :: An error is not an assertion. It may come from the test or the checkout (step 2.3).
- Ask the agent to fix the import :: The import may be fine. Find out what the test ran against first.
- Approve it, the failure is unrelated :: You don't know that yet either.
+ That is not evidence yet. Run it on the right checkout and look for a failed assertion :: Right. Evidence fails with the ticket's value beside the code's (step 2.3).

4. A week after the merge, the sale has run clean: no complaint, no wrong invoice. What does that tell you about the merged pull requests?
+ Only that nobody has yet done what a forgery would get wrong :: Right. Clean books and a hung forgery appeared together in step 3.1.
- That all of them were genuine :: The books in step 3.1 were clean with a forgery hung.
- That any forgery among them is harmless :: It is harmless until the first person tries the thing it gets wrong.
- That the agent's tests were enough :: They were green on forged and genuine alike (step 2.1).
```

## Key takeaways

> [!TAKEAWAYS]
> - **Lab 1 · Looks right is not right.** PR-103 read like the ticket and had 31 green tests. Ask where the expected value came from.
> - **Lab 2 · A description is a claim.** PR-109 said "All 30 tests pass", and 28 ran. Check the claim against the diff.
> - **Lab 3 · Stand on the edge.** Examples sit in the middle. Test the rung start, the half cent and the line the ticket draws.
> - **Lab 4 · Review what is not there.** PR-117's ticket said who may see an invoice. The code never asked who was calling.
> - **Lab 5 · Look the name up.** `tzkit-utils` was not on the index, and `fast-csv` was nine days old beside `fastcsv`.
> - **Lab 6 · Size hides change.** Seven commits called a tidy-up. The same inputs through old and new code found two changes nobody ordered.
> - **Lab 7 · A second opinion is not a signature.** Monocle caught 6 of 16 forgeries. Spend people where a miss costs most.
> - **Lab 8 · Sign for what you can prove.** A right call is worth 8 and a proof 9. Say what you tested, and what you did not.

**Next:** the hammer review with the whole room: what hung, and what was caught. Then [collect your certificate](certificate.html).
