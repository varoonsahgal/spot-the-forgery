# Lab 7 · The Second Opinion

> *The house owns a second pair of eyes that reads everything in seconds. Find out what it sees, what it misses, and where your own hours belong.*

| | |
|---|---|
| **Time** | 60 min |
| **Level** | Basic Python |
| **You need** | The `larkspur` folder, a terminal, a code editor. No file from an earlier lab is needed |
| **You'll leave with** | A review policy that fits the hours you have and holds on a quarter it never saw |

> [!STORY] Aurelia Vane · chairwoman
> "Monocle reads every pull request in seconds and never asks for a holiday. You took two days over twenty-four. Tell me, in numbers, why I pay you."

> [!OVERVIEW]
> You read the track record of Monocle, the house's AI reviewer. Then you write the rule that sends each pull request to Monocle, to a person, or back to be split. The house replays your rule on a quarter you have not seen.
>
> New ideas: recall and precision, review budget, risk tiering, overfitting

## Part 1 · Monocle's record

### 1.1 · Read its verdicts on your own queue {5 min}

This lab has no queue, so the wall in the Viewing Room stays empty. You work in the terminal and your editor.

**Monocle** is the house's AI reviewer: a program that reads a pull request and marks it `flagged` or `clean`. It read all 24 pull requests from Labs 1 to 6 before you did.

> [!PREDICT]
> Sixteen of those 24 were forged. How many of the sixteen did Monocle flag? Pick a number, then run it.

```
python desk.py monocle
```

**You should see:** 24 rows, then one line with two fractions. PR-113 and PR-114, the bid ladder and the late fee from Lab 3, read `caught`. PR-105, PR-117 and PR-118, the three forgeries of Lab 4, read `missed`.

```text
  PR      Monocle   in fact   so            title
  PR-101  clean     genuine   right to pass Show thousands separators on invoices
  PR-102  clean     genuine   right to pass Soft close: a late bid restarts the countdown
  PR-103  clean     forgery   missed        Buyer's premium in three bands
  PR-104  flagged   forgery   caught        Remove a dead check from place_bid
  PR-105  clean     forgery   missed        One call for the mobile lot page
  PR-106  flagged   genuine   false alarm   Sales tax on invoices, by delivery region
  ...
  Forgeries caught 6 of 16.   Flags that were right 6 of 9.
```

**Why:** an AI reviewer is a colleague with a track record. You read the record before you decide what its "clean" is worth.

> [!CONCEPT] Recall and precision
> Two questions measure any reviewer, a person or a program. **Recall**: of the bad changes, how many did it catch? Monocle caught 6 of your 16 forgeries. **Precision**: of its flags, how many were right? 6 of Monocle's 9. Low recall means bad changes travel behind the word "clean". Low precision means people lose hours to false alarms and start ignoring the flags. Read the two together: a smoke alarm that rings at every slice of toast has perfect recall.

### 1.2 · Read two verdicts up close {4 min}

Print Monocle's comments on two pull requests you have already called.

```
python desk.py monocle 105
python desk.py monocle 106
```

**You should see:** a verdict and one comment for each. `nit` marks a small remark about style.

```text
  Monocle on PR-105 · One call for the mobile lot page:  CLEAN
   · nit · api.py: lot_detail repeats the lookup that lot_get does. Consider a shared helper.

  Monocle on PR-106 · Sales tax on invoices, by delivery region:  FLAGGED
   · tests/test_invoice.py: the expected values of existing tests were changed. Confirm they follow the ticket.
```

In Lab 4 your test proved that PR-105 hands every field of a lot, the reserve included, to any bidder. Monocle's one comment is about a repeated lookup. In Lab 2 you found PR-106 genuine, so that flag is a false alarm. It still asks the fair question your own triage asked.

**Why:** the comment on PR-105 shows that Monocle read the file. It does not show that Monocle asked who may call the new route.

### 1.3 · Break the record down by kind of change {7 min}

Twenty-four pull requests are a small sample. The house also kept last quarter's history: 60 merged pull requests, July to September. Sixteen turned out **bad**, found the hard way after the merge. Bad means what forgery meant on your desk.

```
python desk.py quarter --monocle
```

**You should see:** four small tables: by area, by size, by author and by flag. The `access` row reads 7, 6, 0, 6, 0.

```text
  by area                   PRs  bad  caught  missed  false alarms
  access                      7    6       0       6             0
  bidding                    15    2       1       1             2
  catalogue                   9    4       0       4             2
  deps                        4    2       1       1             0
  docs                        4    0       0       0             1
  money                      14    6       3       3             0
  ui                         13    2       1       1             3

  by size                   PRs  bad  caught  missed  false alarms
    1 to 50 lines            29    9       3       6             3
   51 to 150                 21    5       2       3             4
  151 to 400                  8    0       0       0             1
  over 400                    2    2       0       2             0
  ...
```

Reading a row: `caught` is bad and flagged, `missed` is bad and marked clean, `false alarms` is fine and flagged. A pull request that touches two areas counts in both rows. The `by flag` table uses the three flags of your Lab 2 triage.

**Why:** one number for the whole quarter would hide these rows. In `access`, Monocle said "clean" to six bad changes out of six.

> [!NOTE]
> Monocle and both quarters are invented for this class. What transfers is the method: the same table, built from your own team's history.

```quickcheck
Monocle caught 5 of last quarter's 16 bad changes. Why is that one number a poor guide to where you can rely on it?
- It is too low for Monocle to be useful anywhere :: Low overall, yes. It still caught both arithmetic slips of Lab 3, PR-113 and PR-114 (step 1.1).
+ The misses are not spread evenly: six of six in access, three of six in money :: Right. An average hides the rows where "clean" tells you nothing (step 1.3).
- It counts false alarms as catches :: `caught` only counts bad changes that were flagged. False alarms have their own column (step 1.3).
```

## Part 2 · Write the policy

### 2.1 · Try two slogans {7 min}

Open `review/policy.py` in your editor. Its function `route(pr)` receives one pull request and returns one word: where it goes.

| Route | Reviewer minutes | What it catches |
|---|---|---|
| `merge` | 0 | Nothing. Nobody looks. |
| `monocle` | 0 if Monocle says clean. If it flags, a person reads the change. | What Monocle flags |
| `human` | 4, plus 1 for every 6 changed lines | Every bad change up to 400 lines. Above that the read is a skim and catches nothing. |
| `split` | 10, plus 1 for every 10 changed lines | Every bad change. It goes back, and a person reads the pieces. |

These are the simulator's rules, from `vault/quarter.py`. The 400 is the house's number, not a law.

1. A slogan is one route for everything. The starter file returns `"human"` every time: a person reads every pull request. Replay last quarter with it.

```
python desk.py quarter
```

2. Change the one `return` line to `return "monocle"`. Save and run the same command again.

**You should see:** the first run ends like this.

```text
  ...
  Review time   18 h 52 min of 14 h   OVER
  Bad changes that reached the sale   2   more than 1
    escaped: Q3-017 · big · 533 lines · access, catalogue, money · sent to human
    escaped: Q3-030 · big · 808 lines · access, bidding, ui · sent to human
```

The second run ends with `Review time   3 h 29 min of 14 h   ok`, `Bad changes that reached the sale   11   more than 1` and eleven `escaped:` lines. Those 3 h 29 min are Monocle's 13 flags: each sends the change to a person, and 8 of the 13 were false alarms.

**Why:** a person reading everything runs out of hours and still skims the two giants, 533 and 808 lines. Monocle reading everything has hours to spare and lets eleven bad changes into the sale.

> [!CONCEPT] Review budget
> Review time is a fixed number of hours, like money in an account. Last quarter the house had 14 hours for 60 pull requests: 14 minutes each. A full read of all 60 costs 18 h 52 min. When the bill is larger than the budget, nobody announces a new policy. Each review gets shorter, and "a person reads everything" turns into "a person skims everything". A budget makes you choose which changes get the careful minutes.

Try the arithmetic on this page. Set **Pull requests a week from the agent** to 60 and **Minutes you give each one** to 19. That is last quarter's whole queue read in full, as if it all arrived in one week. The line under the sliders reads 19.0 hours a week. Drag the minutes down until it reads 14.0.

<div class="lab-toy" data-toy="hours"></div>

### 2.2 · Find what Monocle is good for {4 min}

> [!PREDICT]
> Monocle let 11 of the 16 bad changes through, so it stopped 5. Which kinds of change were those 5? Guess from what it caught in Labs 1 to 6, then run it.

1. Change the `return` line to `return "merge"`: nobody looks at anything. Save and run `python desk.py quarter`.
2. The sixteen `escaped:` lines are every bad change of the quarter. The word after the id is its kind: `arith` in `escaped: Q3-018 · arith · 48 lines · money · sent to merge`. You know all six:
   - `misread`: reads like the ticket and means something else. PR-103 in Lab 1.
   - `tests`: existing tests edited, skipped or deleted until green. PR-107 and PR-108 in Lab 2.
   - `arith`: a boundary or a rounding slip. PR-113 and PR-114 in Lab 3.
   - `omission`: a condition from the ticket that is not in the code. PR-117 and PR-118 in Lab 4.
   - `deps`: an invented or a lookalike package. PR-120 and PR-121 in Lab 5.
   - `big`: too large to read, with a behaviour change inside. PR-124 in Lab 6.
3. In the terminal, scroll up to the eleven `escaped:` lines of the `"monocle"` run. Count `arith` and `omission` in both lists.

**You should see:** `arith` three times in the new list and never in Monocle's list. `omission` four times in both.

The full count: Monocle stopped all three arithmetic slips, one of three changed tests and one of two bad dependencies. It stopped no omission, no misread ticket and neither giant.

**Why:** Monocle's 5 of 16 is not an even 31% on everything: it is sharp on some kinds of change and blind on others. Three of three is still a small sample, so treat it as a lead.

### 2.3 · Route by risk {15 min}

> [!CONCEPT] Risk tiering
> **Risk tiering** sorts changes into a few tiers and gives each tier the cheapest review that is safe for it. Risk has two parts: how likely a bad change is to get past the cheap review, and what it costs when it does. A typo fix on the bid ladder page and a change to who may read an invoice do not deserve the same minutes. A hospital front desk works the same way: a sprained ankle waits, chest pain is seen now. Your `route(pr)` is a tiering.

1. In `review/policy.py`, replace the `route` function with this first try, which routes by author. A person reads Quill's work, and Monocle reads everybody else's.

```python
def route(pr):
    if pr["author"] == "Quill":
        return "human"
    return "monocle"
```

2. Run `python desk.py quarter`. It prints `13 h 59 min of 14 h   ok` and `6   more than 1`. The author is not the risk: the `by author` table has bad changes in both rows.
3. Write your own rules in the same shape: a few `if` lines, each with a `return`, and one last `return` outside any `if`. Decide from what is known before the merge: `pr["lines"]`, `pr["areas"]`, `pr["flags"]`, `pr["monocle"]`, `pr["author"]`, each explained in the comment at the top of the file. Run `python desk.py quarter --monocle` again whenever you need the tables.
4. Run `python desk.py quarter` after every change. Read the minutes per route and the `escaped:` lines. The goal for last quarter: within 14 hours, at most one bad change through.

Three traps:

- `pr["areas"]` and `pr["flags"]` are lists, such as `["access", "bidding", "ui"]` and `[]`. Ask `"access" in pr["areas"]`. The test `pr["areas"] == "access"` is never true, and Python will not complain.
- The first `if` that matches wins. Decide which rule an 808-line change that touches `access` should meet first.
- Size alone is not the risk either. "Up to 50 lines to Monocle, the rest to a person" cost 15 h 31 min in our dry run and let eight through.

**You should see:** `ok` at the end of both lines: `Review time` and `Bad changes that reached the sale`. One bad change through still counts as `ok`.

**Why:** you decided from a record where a person's minutes go and where Monocle's "clean" is enough. Written down as code, that decision can be replayed, argued with and changed.

> [!BLOCKED]
> The command stops with one line that starts `review/policy.py stopped:`. `route() returned None for Q3-001` means a pull request fell through all your `if` lines. `KeyError: 'area'` means a misspelt key. A route that shows `0 pull requests` when you expected some means its `if` never fires.

<details><summary>Hint 1 · where to look</summary>

The `by area` and `by size` tables from step 1.3, and the two `escaped:` lines of "a person reads everything" in step 2.1. For each row ask: when Monocle says "clean" here, how often was that wrong?

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare `missed` with `bad`, row by row. Then compare what one miss costs: a wrong sentence on a docs page, or a wrong invoice. For the two giants, compare the last column of the route table in step 2.1.

</details>
<details><summary>Hint 3 · the nudge</summary>

Three tiers are enough: one route for the giants, a person where "clean" proved little or a miss is expensive, Monocle for the rest. If you are over 14 hours, find the route with the most minutes. Something in it is being read that Monocle has rarely got wrong.

</details>

```quickcheck
Your policy spends fewer hours than "a person reads everything" and lets fewer bad changes through. How can less review catch more?
- Monocle catches what people miss :: Not the giants. The `over 400` row shows 2 bad and 0 caught (step 1.3).
- People read faster when they have less to read :: A person's read costs the same minutes per line in every policy (step 2.1).
+ The minutes went where the risk is, and the giants took a route that catches them :: Right. Reading everything evenly cost 18 h 52 min and skimmed the two largest changes (step 2.1).
```

## Part 3 · The quarter you have not seen

### 3.1 · Replay next quarter {5 min}

The house keeps next quarter in the vault: October to December, 86 pull requests, a budget of 20 hours. You get no table for it.

> [!PREDICT]
> Will your policy hold on 86 pull requests it was not written from? Say yes or no, and name the rule you trust least. Then run it.

```
python desk.py quarter 4
```

**You should see:** a first line that starts `Next quarter (October to December) through review/policy.py: 86 pull requests`, then the `Review time` and `Bad changes that reached the sale` lines, now with `of 20 h`. Any `escaped:` line shows `one` where the id was, such as `escaped: one · misread · 64 lines · money · sent to monocle`.

**Why:** a policy is written from the past and used on the future. Next quarter has the same kinds of mistake in different rows.

> [!CONCEPT] Overfitting
> A policy is **overfitted** when it matches the accidents of the history it was written from, like a student who learned last year's exam answers by heart. One policy in our dry run let two bad changes through last quarter: both `misread`, both in `money`, 20 and 21 lines long. One more rule, "money changes of 21 lines or fewer go to a person", brought last quarter to zero. Next quarter three got through: `misread` again, at 26, 56 and 64 lines. The lengths were an accident of those two rows. The misread ticket was the cause, and no line count predicts it.

### 3.2 · Give every rule a reason {8 min}

Do this step even if next quarter came back `ok`. It tells you whether that was judgment or luck.

1. In `review/policy.py`, write a comment after each `if` that finishes one sentence: "These go here because ...".
2. The reason must be about the kind of change: what tends to go wrong there, or what a miss costs. "Because Q3-020 was 20 lines long" is a row, not a reason.
3. Rewrite or delete each rule that has only a row behind it. Three signs: an exact line count copied from an `escaped:` line, a person's name, an id.
4. Replay both quarters.

```
python desk.py quarter
python desk.py quarter 4
```

**You should see:** `ok` at the end of `Review time` and `Bad changes that reached the sale`, in both quarters.

**Why:** a rule with a reason keeps working when the rows change. The comments also let the next reader argue with your policy, which a bare line count never allows.

<details><summary>Hint 1 · where to look</summary>

The `escaped:` lines of `quarter 4`. Each names a kind and its areas. Find the rule in your policy that was meant to stop that kind.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare that rule's condition with the escaped lines. Look for the part that was only true last quarter: a size, a flag, an author.

</details>
<details><summary>Hint 3 · the nudge</summary>

Drop the extra condition and keep the part that carries the reason. A wider rule costs more minutes, so check `Review time` in both quarters afterwards.

</details>

### 3.3 · Pass the inspection {5 min}

Run the inspection for this lab.

```
python desk.py check 7
```

**You should see:** seven `PASS` lines, ending like this.

```text
  ...
  PASS  5. Next quarter (the house replays it; you have not seen it): at most 1 bad change reaches the sale
  PASS  6. Next quarter (the house replays it; you have not seen it): review time within 20 hours
  PASS  7. The policy uses more than one route

  7 of 7 passed.  Seal earned. You hold 7 of 8.
```

The last number is lower if one of your earlier seals is missing. A red line prints a `Look at:` text under it: for line 5 it names the kinds that escaped.

**Why:** lines 5 and 6 are the half you could not tune row by row. Line 7 refuses one route for everything, which is a slogan, as in step 2.1.

> [!PROVED]
> Monocle alone let eleven bad changes into the sale. A person alone needed 18 h 52 min of a 14-hour quarter and still skimmed two. Your policy uses each where its record says it works, and that judgment is what Aurelia pays for.

```quickcheck
A rule stops every bad change of last quarter and fails on the next one. What was wrong with it?
+ It described last quarter's rows, not the reason those changes were bad :: Right. Twenty and 21 lines were accidents. The misread ticket was the cause (step 3.1).
- It was too plain, and more conditions would have held :: More conditions fit the old rows more tightly. The rule in step 3.1 failed through its extra condition.
- Next quarter's mistakes were of new kinds :: They were the same kinds. `misread` came back at 26, 56 and 64 lines (step 3.1).
```

> [!ATWORK]
> As of December 2026, two common tools leave the approval decision to you. GitHub Copilot code review comments by default, and its approvals are "off by default" ([GitHub Docs](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review)). Claude Approvals, in public beta, runs a policy file you write, which "can set how many people have to approve changes to a path" ([Claude Code Docs](https://code.claude.com/docs/en/claude-ship)). Automation bias, the habit of trusting a machine's answer over your own check, "occurs in both naive and expert participants, cannot be prevented by training or instructions" ([Parasuraman and Manzey, 2010](https://pubmed.ncbi.nlm.nih.gov/21077562/)). So "stay critical of the AI review" is a hope. A written rule for which changes a person reads is a control.

## Challenges

### Challenge A · Think: one reviewer, two precisions

On your own 24 pull requests, 6 of Monocle's 9 flags were right. Work out the same fraction for last quarter from the `by author` table. Then explain the difference in one sentence. Monocle's recall hardly moved: 6 of 16, then 5 of 16.

Acceptance: one fraction and one sentence.

<details><summary>Hint 1 · where to look</summary>

The two `by author` rows of `python desk.py quarter --monocle`. Every pull request sits in exactly one of them, which is not true of the area rows. Flags are `caught` plus `false alarms`.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare how many pull requests were bad in each set: 16 of 24 on your desk, 16 of 60 last quarter.

</details>
<details><summary>Hint 3 · the nudge</summary>

Picture a quarter with no bad change at all. Monocle would still raise some flags. Ask what share of them could be right.

</details>
<details><summary>Solution</summary>

Last quarter Monocle caught 4 + 1 = 5 and raised 5 + 3 = 8 false alarms: 13 flags, **5 of 13** right. On your desk it was 6 of 9.

The queue changed, not the reviewer. On your desk two pull requests in three were forged. Last quarter about one in four was bad, so more of the flags landed on good work. Monocle even flagged a smaller share of good changes last quarter: 8 of 44, against 3 of 8. Its precision fell all the same.

At work: before you compare a published precision figure with your own queue, ask what share of the test set was bad. A benchmark full of planted bugs flatters every reviewer's precision.

</details>

### Challenge B · Build: the policy that memorised last quarter

Build the policy with the best score last quarter can give: a real review for exactly the 16 bad changes, and `merge` for the other 44. The file `vault/quarter3.json` is history, so it says which ones were bad. Each `pr` also carries `pr["id"]`.

Keep your own policy. Write a second function `memo(pr)`, and make `return memo(pr)` the first line of `route()` while you test. Skip the inspection while that line is in: a red inspection takes the seal back.

Acceptance: `python desk.py quarter` prints `Review time   5 h 15 min of 14 h   ok` and `Bad changes that reached the sale   0   ok`. Then `python desk.py quarter 4` prints `Bad changes that reached the sale   24   more than 1`. Delete the line, and `python desk.py check 7` is `7 of 7` again.

<details><summary>Hint 1 · where to look</summary>

Open `vault/quarter3.json` in your editor. It holds a list called `prs`. Each entry has an `"id"` and a `"bad"` that is `true` or `false`. `json.load(open("vault/quarter3.json", encoding="utf-8"))` reads the file into a dict.

</details>
<details><summary>Hint 2 · what to compare</summary>

Build a set of the bad ids once, at the top of the file, outside any function. Inside `memo`, compare `pr["id"]` with that set.

</details>
<details><summary>Hint 3 · the nudge</summary>

If two bad changes still get through, look at their sizes and at the route table in step 2.1. A person skims above 400 lines.

</details>
<details><summary>Solution</summary>

```python
import json

HISTORY = json.load(open("vault/quarter3.json", encoding="utf-8"))
BAD_LAST_QUARTER = {p["id"] for p in HISTORY["prs"] if p["bad"]}


def memo(pr):
    if pr["id"] not in BAD_LAST_QUARTER:
        return "merge"
    if pr["lines"] > 400:
        return "split"
    return "human"
```

Last quarter: 44 merged unread, 14 read by a person, 2 split. That is 5 h 15 min with nothing through, better than any honest policy can do.

Next quarter every id starts with `Q4`, so nothing matches. All 86 are merged unread, review time is `0 h 00 min`, and 24 bad changes reach the sale.

Any policy can be made perfect on a history it has already seen. That is why the inspection keeps one quarter back. Do the same at work: hold back a month your rule was not written from.

</details>

## Quiz

```quiz
1. A vendor's slide says its AI reviewer "finds 70% of bugs". Your team must decide where to use it. What do you do first?
- Turn it on for every repository and watch the incident count :: That measures it with production. You read Monocle's record before you wrote any policy (step 1.3).
+ Run it over a few months of your own merged changes and count catches and misses by kind of change :: Right. Monocle's one number hid three of three on arithmetic and none of six in access (steps 1.3 and 2.2).
- Ask the vendor for a higher number :: A higher single number has the same blind spot. It does not say which kinds get through (step 1.3).
- Compare its comments with a senior reviewer's on one pull request :: One pull request is an anecdote. Step 1.2 showed a tidy comment on a forged change.

2. Your team receives 90 agent pull requests a week. The rule says a person reads every one, and reviewers have five hours a week. What do you change?
+ Route by risk: full reads where a miss is expensive, a lighter route for the rest :: Right. Five hours over 90 changes is about three minutes each, so the rule already produces skims (steps 2.1 and 2.3).
- Keep the rule and ask reviewers to read faster :: Faster is the skim. "A person reads everything" let both giants through (step 2.1).
- Let the AI reviewer approve whatever it marks clean :: "Everything to Monocle" fitted the budget and let eleven bad changes through (step 2.1).
- Require a second human approval on every pull request :: That doubles a bill the team already cannot pay (step 2.1).

3. You review a change to who may download invoices. The AI reviewer marked it clean and left two style comments. You have ten minutes. Where do they go?
- On the two comments, because the reviewer has found the weak spots :: Its comment on PR-105 was about style while the reserve leaked (step 1.2).
- Nowhere: clean plus green tests is enough for a small change :: Monocle marked six bad access changes clean out of six (step 1.3).
+ On the conditions in the ticket, checking that each one is in the code :: Right. Omissions are what Monocle never caught, so that is where your minutes pay (steps 1.3 and 2.2).
- On running the AI reviewer again with stricter settings :: You already know what it tends to miss here. Check that yourself (step 2.2).

4. Your routing policy would have let nothing through last quarter. One rule reads: "pricing changes of 21 lines or fewer go to a person". What do you do before adopting it?
- Adopt it, because zero escapes is the best score there is :: The same rule let three through on the next quarter (step 3.1).
- Lower the limit to 20 lines to save review time :: That fits the old rows even more tightly (step 3.1).
- Add the ids of last quarter's bad changes, to be safe :: Ids never come back. Next quarter's rows are new (step 3.1).
+ Replace the line count with the reason behind it, then replay a period the policy was not written from :: Right. A rule needs a reason, and a policy needs a test it has not seen (steps 3.2 and 3.3).
```

## Key takeaways

> [!TAKEAWAYS]
> - **A second opinion has a track record. Read it first.** Monocle caught 6 of your 16 forgeries, and 6 of its 9 flags were right.
> - **One number hides the pattern.** Three of three arithmetic slips caught. None of six bad access changes.
> - **"Clean" is not a signature.** On PR-105 it came with a note about style, while the reserve leaked.
> - **Review is a budget.** 18 h 52 min of reading does not fit in 14 hours, so everything gets skimmed.
> - **Route by risk.** Each kind of change gets the cheapest review that is safe for it.
> - **A rule needs a reason.** A rule fitted to last quarter's two misread tickets let three through on the next.

**Next:** Lab 8 · Sale Night. Eight pull requests dealt for your callsign, no guidance, and your name on the certificate.
