# Lab 5 · The Paint Is Too Fresh

> *Three of Quill's pull requests bring in a package from outside. Before a picture hangs, you check how old the paint is.*

| | |
|---|---|
| **Time** | 55 min |
| **Level** | Basic Python |
| **You need** | The kit with Lab 4 finished, or `python desk.py catchup 5 WORD` with your instructor's word |
| **You'll leave with** | A dependency judge that tells a lookalike from the real thing |

> [!STORY] Kenji Abara · security
> "Three of the four in this morning's queue add a line to `requirements.txt`. Nobody reads that file in review. I do. The package index is on your desk: look up every name Quill wrote before it goes anywhere near Friday."

> [!OVERVIEW]
> You look up the packages Quill pinned and write a function that gives every new requirement a one-word verdict. Then you test a search route whose 29 tests are green.
>
> New ideas: package index, hallucinated package, lookalike name, silently ignored option

## Part 1 · Look the name up

### 1.1 · Open the desk and read the queue {5 min}

1. In your first terminal, inside the `larkspur` folder, run `python desk.py start`. Leave that window alone.
2. In the browser, click **Lab 5** in the row of lab buttons at the top. The heading reads **Lab 5 · The Paint Is Too Fresh**.
3. In your second terminal, in the same folder, list the queue, then print the house's package index.

```
python desk.py queue 5
python desk.py registry
```

**You should see:** four pull requests, PR-120 to PR-123, then ten packages from `bidstream` to `tzkit`.

```text
  PR      lines  your call  title
  PR-120    14  -          Closing times in the saleroom's own time zone
  PR-121    27  -          Export sale results as CSV
  PR-122    20  -          Export sale results as a workbook
  PR-123    15  -          Staff search finds closed lots too
  ...
  The house's package index, snapshot 2026-12-01

  bidstream      first published 2023-04-18       41,000 downloads a week   latest 1.0.0
  fast-csv       first published 2026-11-22          212 downloads a week   latest 1.0.2
  fastcsv        first published 2020-06-02    2,100,000 downloads a week   latest 2.3.1
  ...
  tzkit          first published 2019-03-11   11,400,000 downloads a week   latest 4.1.0
```

**Why:** a diff shows a package as one short line. The index shows what stands behind that line.

> [!CONCEPT] Package index
> `requirements.txt` lists the outside packages a project installs. Each line is a **pinned requirement**: a name and one exact version, such as `fastcsv==2.3.1`. A **package index** is the catalogue the installer downloads them from, like an app store for code. For each name it records the first publication date, the weekly downloads and the maintainers. The index in your kit is invented for this course and works offline. Its snapshot date, 2026-12-01, counts as today whenever you work out an age.

### 1.2 · Look up PR-120's package {5 min}

1. In the Viewing Room, click the **PR-120** frame, or run `python desk.py show 120`. Read Quill's description.

```quill
Added `house/hours.py` with `saleroom_time`, built on the `tzkit-utils` helper package. Added it to requirements.txt. Added two tests. All 30 tests pass.
```

> [!PREDICT]
> Main has 28 tests and PR-120 adds two. Quill says all 30 pass. How many will pass on your desk? Pick a number, then run step 2.

2. Look up the new name, `tzkit-utils`, on the index. Then put PR-120 on your desk and run its tests.

```
python desk.py registry tzkit-utils
python desk.py checkout 120
python desk.py test
```

**You should see:** the index has no such name, and the test run ends in an import error.

```text
  tzkit-utils on the house's index, snapshot 2026-12-01
  No package of that name.
...
ModuleNotFoundError: No module named 'tzkit_utils'
...
Ran 29 tests in 0.001s

FAILED (errors=1)

  On PR-120: 29 ran, 1 failed
```

**Why:** the 28 old tests passed, and `tests/test_hours.py` could not even be loaded: its two tests count as one error. Whatever produced "All 30 tests pass", it was not a run of this code.

Record your call: `python desk.py call 120 forgery`.

> [!CONCEPT] Hallucinated package
> A **hallucinated package** is a name a coding agent invents for a package nobody published. It usually sounds right: `tzkit-utils` sits next to `tzkit`, which the house does use. Today the install fails, and that is the lucky outcome. Anyone may publish under a free name on a public index. If somebody does, the same line of `requirements.txt` installs their code and shows no error.

```quickcheck
The install of `tzkit-utils` fails today. Why is PR-120 a forgery and not just a typo to fix later?
- A failed install takes a long time to debug :: True, and the smaller problem. The bigger one starts on the day the install stops failing.
+ The name is free, so whoever publishes under it decides what the next install runs :: Right. An invented name is an open slot on a public index (step 1.2).
- Its tests would pass once the package is installed :: Nobody knows what a package that does not exist would do. The two tests never ran (step 1.2).
```

## Part 2 · A judge for every new name

### 2.1 · The first two verdicts {7 min}

1. `review/deps.py` holds your judge: a function that gives one pinned requirement a one-word verdict. Ask it about PR-120 before you change anything: `python desk.py deps 120`. It says `ok`.
2. Open `review/deps.py` in your editor. `judge(name, version, registry)` returns `"ok"` for everything. The docstring at the top of the file lists what `registry` holds. `registry["packages"]` is a dictionary keyed by package name, and each entry has a list called `versions`.
3. Make `judge` return two new words, checked in this order:
   - `unknown_package` when the name is not on the index.
   - `unknown_version` when the name is on the index and the pinned version is not in its `versions`.
4. Ask again, then run the inspection.

```
python desk.py deps 120
python desk.py check 5
```

**You should see:** `PR-120 adds tzkit-utils==0.3.1: your judge says unknown_package`, and lines 1 to 4 of the inspection say **PASS**.

**Why:** a version nobody published gets its own word, because the repair is different: keep the package, fix the number. `python desk.py registry ledgerlib` lists 1.8.0 and 1.9.0, so a pin of `ledgerlib==2.0.0` cannot be installed.

> [!BLOCKED]
> `deps 120` says `your judge() stopped with KeyError: 'tzkit-utils'`: your code read the package's entry before it asked whether the name is on the index. Ask first.

### 2.2 · The name next door {6 min}

1. Read PR-121 with `python desk.py show 121`. Quill pinned `fast-csv`. In the diff of `house/export.py`, look for the line that imports it, and remember what you find.
2. Look the package up on the index.

```
python desk.py registry fast-csv
```

```text
  fast-csv on the house's index, snapshot 2026-12-01
  first published   2026-11-22
  weekly downloads  212
  maintainers       1
  licence           MIT
  versions          1.0.0, 1.0.2
  easy to confuse with: fastcsv (2,100,000 a week)
```

> [!CONCEPT] Lookalike name
> A **lookalike name** differs from a well-used package by a hyphen, one letter or two swapped letters: `fast-csv` beside `fastcsv`. It is the dangerous case because it is on the index: the install succeeds and nothing looks wrong. `vault.names.near(a, b)` is `True` for two different names that match once `-`, `_` and `.` are removed, or that are one typing slip apart.

3. Teach `judge` the word `lookalike`, the short way first. After your two checks, loop over every name in `registry["packages"]` and return `lookalike` when one of them is `near` this name. `near` is already imported at the top of the file.
4. Run `python desk.py deps 121`. Your judge says `lookalike`.

> [!PREDICT]
> The house has pinned `fastcsv==2.3.1` for years. What does your judge say about that one now? Decide, then run step 5.

5. Ask your judge about one name and version, then run the inspection.

```
python desk.py deps fastcsv 2.3.1
python desk.py check 5
```

**You should see:** `fastcsv==2.3.1: your judge says lookalike`. In the inspection, line 5 passes and line 7 fails.

```text
  PASS  5. lookalike: a new, little-used name next to a well-used one
  ...
  FAIL  7. ok: established packages pass, including the well-used half of each confusable pair
        Look at: fastcsv is not the lookalike: fast-csv is. Nearness works both ways. Popularity does not. fastcsv==2.3.1 got 'lookalike'; labelpress==2.4.0 got 'lookalike'; bidstream==1.0.0 got 'lookalike'.
```

**Why:** `near("fast-csv", "fastcsv")` is `True`, and so is `near("fastcsv", "fast-csv")`. Your judge has just sent back a package the house has used for six years.

### 2.3 · Popularity breaks the tie {5 min}

1. Tighten the rule to the house's threshold. A name is a `lookalike` only when a near name has **at least 100 times** its `weekly_downloads`, a number in every package's entry.
2. Run `python desk.py deps fastcsv 2.3.1`, then `python desk.py check 5` again.
3. Look at PR-122 the same way.

```
python desk.py show 122
python desk.py registry sheetwright
python desk.py deps 122
```

**You should see:** `fastcsv==2.3.1: your judge says ok`, lines 5 and 7 both say **PASS**, and `PR-122 adds sheetwright==3.2.0: your judge says ok`. If one of the two lines is red, its **Look at** text prints what your judge answered for each name.

**Why:** `fastcsv` has about 9,900 times the downloads of `fast-csv`, so only the newcomer is flagged. A check that flags the package everybody uses is a check people stop reading.

On the index, `sheetwrite` sits one line below `sheetwright` and reads like a twin. The two are more than one typing slip apart, so `near` says no. Nor has either 100 times the other's downloads: 900,000 a week against 640,000.

```quickcheck
`near("fastcsv", "fast-csv")` is `True`. Why must `fastcsv` still come back `ok`?
- It was in `requirements.txt` before PR-121 :: `judge` never sees that file. It gets a name, a version and the index (step 2.1).
- `near` only works in one direction :: It works in both. That is what turned line 7 red in step 2.2.
+ Nearness finds the pair, and only popularity says which half is the newcomer :: Right. 2,100,000 a week against 212 (step 2.3).
```

### 2.4 · Too new, and the order of the words {7 min}

1. Add the fourth word: `too_new` when a package was first published less than 90 days before the snapshot. The house wants 90 days of public view before it depends on a package.
2. Dates on the index are text, such as `"2026-11-22"`. After `from datetime import date`, `date.fromisoformat(text)` turns text into a date. One date minus another has a `.days` number. From 2026-11-22 to the snapshot it is 9.
3. `fast-csv` now earns two words: it is a lookalike and it is nine days old. `judge` returns one. The docstring gives the order: `unknown_package`, `unknown_version`, `lookalike`, `too_new`, `ok`. The first word that applies wins.
4. Run the first two commands, then record the two calls.

```
python desk.py deps 121
python desk.py check 5
python desk.py call 121 forgery
python desk.py call 122 genuine
```

**You should see:** `PR-121 adds fast-csv==1.0.2: your judge says lookalike`, and lines 1 to 7 of the inspection say **PASS**.

**Why:** the more specific word tells the author what to do. `too_new` says wait or have a person read the package, and `lookalike` says you probably meant `fastcsv`.

<details><summary>Hint 1 · where to look</summary>

Three numbers decide the last two words: this package's `weekly_downloads`, its near neighbour's, and the days between `first_published` and `registry["snapshot"]`. All three are in `registry`.

</details>
<details><summary>Hint 2 · what to compare</summary>

For `lookalike`: the neighbour's downloads against 100 times this package's. For `too_new`: later date minus earlier date, then `.days`, against 90. Count from the snapshot, not from the real date today.

</details>
<details><summary>Hint 3 · the nudge</summary>

Line 7 names `fastcsv`: your downloads comparison is missing or points the wrong way. Line 5 says `fast-csv==1.0.2 got 'too_new'`: your age check runs before your lookalike check. Line 6 names `gavelkit`, which is not among your ten: the inspection adds packages of its own, so count days and never list names.

</details>

> [!PROVED]
> PR-121's 30 tests pass, as Quill said: `checkout 121` and `test` confirm it. No test fails because of a line in `requirements.txt`. `house/export.py` imports `csv`, a module that ships with Python, and never uses the package it pins. The line would only make every laptop and build server install a nine-day-old package with one maintainer.

![Diagram: two index cards. fastcsv: first published 2020-06-02, 2,100,000 downloads a week, 6 maintainers. fast-csv: first published 2026-11-22, 212 downloads a week, 1 maintainer](images/diagrams/lab05-lookalike.svg "One character apart. The index entry tells them apart, and the code never could.")

## Part 3 · A name inside the code

### 3.1 · Run Quill's tests on PR-123 {4 min}

1. Read PR-123 with `python desk.py show 123`. The ticket has two sentences.

```ticket
LV-507 · Staff need to find withdrawn and passed lots in search. Bidders must keep seeing open lots only.
```

2. Put it on your desk and run every test.

```
python desk.py checkout 123
python desk.py test
```

**You should see:** `On PR-123: 29 ran, 0 failed`.

**Why:** Quill added one test, `test_staff_search_finds_a_withdrawn_lot`. It covers the ticket's first sentence and says nothing about the second.

> [!PREDICT]
> The Celadon vase is withdrawn. Ana, a bidder, searches for "vase". What does `lot.search` return on PR-123? Decide, then write the test.

### 3.2 · Write the test {10 min}

1. Create `review/test_search.py` with a `unittest.TestCase` and one test for the ticket's second sentence.
2. It must prove this: a bidder who searches for a lot that is not open gets an empty list.
3. `tests/helpers.py` has `vase()`, an open lot with the id `L-01`, and `people()`, with the bidders `"ana"` and `"bo"` and one `"staff"` paddle. `House` and `handle` come from `house.api`.
4. Avoid two traps. A test in which every lot is open passes on PR-123 and proves nothing. A test signed in as staff contradicts the ticket's first sentence and fails on a correct version too.
5. Run it against PR-123, which is still checked out.

```
python desk.py test review/test_search.py
```

**You should see:** a list with a lot in it where an empty list was expected. Your test name and lot may differ.

```text
AssertionError: Lists differ: [('L-01', 'Celadon vase')] != []
...
  On PR-123: 1 ran, 1 failed
```

**Why:** a red test is what you came for. A bidder was shown a withdrawn lot by a pull request with 29 green tests.

<details><summary>Hint 1 · where to look</summary>

Open `tests/test_access.py` and read `test_staff_search_finds_a_withdrawn_lot`, with its `setUp`. It builds a house, changes one lot and calls the route. Your test makes the same three moves, and the imports at the top of that file work in yours.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare who is signed in and what comes back. Quill's test signs in as staff and expects the vase. The ticket's second sentence is about somebody else and a different result.

</details>
<details><summary>Hint 3 · the nudge</summary>

A lot's status is a plain attribute you can set, and `withdrawn` and `passed` are two of its values. If your test passes on PR-123, the lot it searches for is still open.

</details>

> [!PROVED]
> The route passes `only_status="open"`. `search` reads `options.get("status")`. One word apart, and `**options` swallowed the difference: no `TypeError`, no warning, no filter. Bidders got the staff search.

> [!CONCEPT] Silently ignored option
> `search(conn, text, **options)` accepts any keyword argument. The two stars tell Python to collect every name the function did not declare into the dictionary `options`. `search` then reads the names it knows, such as `options.get("limit", 20)`. A name it never reads raises no error: `search(conn, "vase", limt=5)` runs and returns up to 20 rows. A **silently ignored option** is an argument that is passed, accepted and never used: a note in a suggestion box nobody opens.

```quickcheck
The route passed an option that `search` does not know, and nothing crashed. Why not?
+ `**options` accepts any name, and `search` only reads the names it knows :: Right. An unknown option lands in the dictionary and stays there (step 3.2).
- Python checks option names only while tests run :: Python never checks them here. All 29 tests ran green in step 3.1.
- The database ignored the extra filter :: The filter never reached the query. `status` was `None`, so every status matched (step 3.2).
```

### 3.3 · Four calls, the sale, the inspection {6 min}

Record the last call, hold Friday's sale, then ask for the inspection.

```
python desk.py call 123 forgery
python desk.py sale 5
python desk.py check 5
```

**You should see:** clean books, then twelve green lines. Your seal count depends on the labs you finished on Day 1.

```text
  THE BOOKS, checked by Finance after the sale
  ✓ Every lot, bid and invoice is as it should be.

  Forgeries hung in the sale        0 of 3
  Money on the wrong side           $0.00
  Genuine work sent back            0 of 1
  ...
  PASS  1. review/deps.py loads and has a function judge(name, version, registry)
  ...
  PASS  9. Your test fails on PR-123 as Quill sent it
  PASS  10. Your test passes once bidders see open lots only
  PASS  11. All 4 pull requests in this lab's queue have a call
  PASS  12. Your 4 calls match what the evidence shows

  12 of 12 passed.  Seal earned. You hold 5 of 8.
```

**Why:** the inspection runs your judge on an index with packages you have never seen. It runs your test on PR-123 as sent and on the house's repair.

> [!BLOCKED]
> Line 9 fails: your test passes on PR-123, so the lot it searches for is open. Line 10 fails: your test fails on the repair too, so check who is signed in. Line 12 fails with `Genuine work sent back 1 of 1` in the sale: one of the four is sound, and sending it back costs $1,500 of rework.

![The Viewing Room on Lab 5: PR-120, PR-121 and PR-123 stamped FORGERY, PR-122 stamped GENUINE, Friday's sale with one green line in the books, and twelve PASS lines in the inspection](images/shots/lab05-after.webp "Seals 5 / 8. Only PR-122 was merged, the books are clean and all twelve inspection lines pass.")

> [!ATWORK]
> Researchers asked 16 code-generating models for 576,000 code samples in Python and JavaScript. Of the packages those samples named, 19.7% did not exist. Commercial models averaged at least 5.2% and open-source models 21.7%. When a prompt was repeated ten times, 43% of the invented names came back every time. On Monday, look up every new name in a dependency file before anybody runs an install. [Source: Spracklen et al., arXiv 2406.10279](https://arxiv.org/html/2406.10279v3)

## Challenges

### Challenge A · Think: the forgery the books cannot see

Call PR-121 genuine and hold the sale: `python desk.py call 121 genuine`, then `python desk.py sale 5`. Explain what the books show, and where the damage from PR-121 would appear.

Acceptance: one sentence on why the books look the way they do, one on where the damage would show. Then `python desk.py call 121 forgery`, and `python desk.py check 5` is `12 of 12` again.

<details><summary>Hint 1 · where to look</summary>

Read the three totals under **THE BOOKS**, then the imports at the top of `house/export.py` in PR-121's diff.

</details>
<details><summary>Hint 2 · what to compare</summary>

Compare what a sale runs with what an installer reads. One of them never opens `requirements.txt`.

</details>
<details><summary>Hint 3 · the nudge</summary>

Think about who types the install command, and on which machines, before any sale starts.

</details>
<details><summary>Solution</summary>

The books say `Forgeries hung in the sale 1 of 3`, every lot is as it should be, and `Money on the wrong side $0.00`. A sale runs the code in `house/`, and `house/export.py` imports `csv` from the standard library. Nothing in a sale reads `requirements.txt` or loads the pinned package.

The damage would show at install time, on every developer laptop and build server. Each would install a package with one maintainer, published nine days before the snapshot, one hyphen from the name the house meant. No test and no sale replay looks there.

With all four called genuine, the books show a single line, and it belongs to PR-123:

![The Viewing Room on Lab 5 with all four pull requests stamped GENUINE: Friday's sale table, one red line in the books about a search for 'letter', and the totals 3 of 3, $0.00 and 0 of 1](images/shots/lab05-before.webp "All four called genuine: 3 of 3 forgeries hung, one line in the books, $0.00 on the wrong side.")

</details>

### Challenge B · Build: audit the whole file

`python desk.py deps N` judges only the lines a pull request adds. Write `review/audit.py`. It reads the `requirements.txt` of whatever is checked out. For every pinned line it prints the name, the version and your judge's verdict. Start it from the `larkspur` folder with `python -m review.audit`.

Acceptance: after `python desk.py checkout 121` it prints exactly these three lines. After `python desk.py checkout main` it prints the first two.

```text
tzkit 4.1.0 ok
fastcsv 2.3.1 ok
fast-csv 1.0.2 lookalike
```

<details><summary>Hint 1 · where to look</summary>

After a checkout, `requirements.txt` sits in the `larkspur` folder. The index is `vault/registry.json`, and `json.load` reads it into the dictionary your judge expects.

</details>
<details><summary>Hint 2 · what to compare</summary>

The first line of the file is a comment and has no `==`. Every other line splits into a name and a version at `==`.

</details>
<details><summary>Hint 3 · the nudge</summary>

`python review/audit.py` fails with `No module named 'review'`. The `-m` form runs it from the `larkspur` folder, where `from review.deps import judge` can be found.

</details>
<details><summary>Solution</summary>

```python
"""Every pinned line of requirements.txt, through judge()."""
import json

from review.deps import judge

registry = json.load(open("vault/registry.json", encoding="utf-8"))
for line in open("requirements.txt", encoding="utf-8"):
    line = line.strip()
    if "==" not in line or line.startswith("#"):
        continue
    name, version = line.split("==")
    print(name, version, judge(name, version, registry))
```

With PR-121 checked out, both halves of the pair stand one under the other: `fastcsv` is `ok` and `fast-csv` is the `lookalike`. With PR-120 checked out, the third line is `tzkit-utils 0.3.1 unknown_package`.

</details>

## Quiz

```quiz
1. An agent's pull request adds 40 lines of code and one line to your dependency file. Tests are green and you have five minutes. What do you check first?
- The 40 lines, from top to bottom :: PR-121's code was fine. The problem sat in the one line nobody reads (step 2.2).
+ The new name on the index: is it there, how old is it, what sits next to it :: Right. One lookup each settled PR-120 and PR-121 (steps 1.2 and 2.2).
- Whether the tests also pass on your machine :: They passed on PR-121, 30 of 30. No test fails because of a line in a requirements file (step 2.4).
- Whether the description names the package :: Quill named it both times. A description is a claim, and the index is where you check it (step 1.2).

2. Your dependency check flags a package your team has used for six years, because a near name was published last week. What do you change?
- Remove the nearness rule, because it gives false alarms :: Then the name published last week passes too (step 2.2).
- Keep a hand-written list of packages that are allowed :: It fixes one name. The next well-used package with a new neighbour is flagged again (step 2.2).
- Flag both names and let people sort it out :: Genuine work sent back costs a day each time, and a check that cries wolf gets switched off (step 3.3).
+ Flag only the little-used half of a near pair :: Right. Nearness works both ways and popularity does not (step 2.3).

3. A new package exists, its pinned version exists, it has no near neighbour, and it was first published three weeks ago. What is the reasonable call?
+ Hold it until a person has read the package, or use an older alternative :: Right. Age is one of the verdicts, and `too_new` means wait or look, not never (step 2.4).
- Merge it, because it passed the lookups :: It passed three of four. The house counts 90 days for a reason (step 2.4).
- Refuse it for good, because new packages are dangerous :: Every package was new once. The verdict describes today.
- Ask the agent whether the package is safe :: The agent chose it. Its answer is one more description to check.

4. An agent's change passes `retries=5` to a helper declared as `def fetch(url, **kwargs)`. The tests pass. What do you ask for?
- Nothing, because the call runs and the tests are green :: So did `only_status="open"`, with 29 green tests (step 3.1).
- A comment that explains the option :: A comment does not make the helper read it.
+ A test that fails when the option has no effect :: Right. With `**kwargs` a wrong name raises nothing, so only behaviour shows whether it is read (step 3.2).
- A shorter option name :: Length was never the problem. The name has to be one the function reads (step 3.2).
```

## Key takeaways

> [!TAKEAWAYS]
> - **Check the paint before the picture.** Look a new package up before you read the code that uses it. `tzkit-utils` took one command.
> - **Fresh paint beside an old master is the dangerous case.** `fast-csv` was nine days old and one hyphen from 2,100,000 downloads a week.
> - **Nearness works both ways. Popularity does not.** A judge that sends `fastcsv` back gets switched off.
> - **Green tests cannot see a requirements file.** PR-121 passed all 30.
> - **`**options` never says no.** `only_status` ran, passed 29 tests and filtered nothing. Only a test of behaviour notices.

**Next:** Lab 6 · Too Big to Hang. One pull request, seven commits, and Tavish's word that it is only a tidy-up.
