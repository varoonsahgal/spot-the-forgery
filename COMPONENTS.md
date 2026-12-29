# Authoring components (Markdown → HTML)

Labs are Markdown files in `labs/`, built into `docs/labNN.html` by `tools/build.mjs` (`cd tools && npm run build`). Pages in `pages/*.md` use the same components. Raw HTML is allowed but rarely needed. After building, run `python3 tools/check.py`.

## Page header (required, exactly this shape)

```markdown
# Lab 3 · Under the Lamp

> *One-sentence tagline in the theme's voice. Shown under the title.*

| | |
|---|---|
| **Time** | 75 min |
| **Level** | Intermediate |
| **You need** | The kit with Lab 2 finished |
| **You'll leave with** | Four tests aimed where examples never look |
```

The table becomes chips in the masthead.  The lab timer and the route strip come from `tools/build.mjs` (LABS list), so the **Time** row must match it.

## Story beat (opens every lab; one per lab)

```markdown
> [!STORY] Soledad Finch · Finance
> "The invoice for the harbour sketch is a thousand dollars light. Who signed this off?"
```

Cast: Imara Quist (head authenticator), Tavish Brennan (engineering manager), Soledad Finch (finance), Kenji Abara (security), Aurelia Vane (chairwoman). Quill is the coding agent, Monocle the AI reviewer. All fictional.

## Overview (after the story; one per lab)

```markdown
> [!OVERVIEW]
> You build X, prove it with Y, and break it on purpose with Z.
>
> New ideas: boundary value, property test
```

The `New ideas:` line becomes chips. Each listed idea must get a `[!CONCEPT]` box in the step where it first appears.

## Parts and steps

```markdown
## Part 1 · Call it by eye

### 1.1 · Read the queue {5 min}
### 1.4 · A second example from the ticket {stretch}
### 3.2 · Watch the sale replay {demo 10 min}
```

- `##` = a Part (goes in the page's table of contents). `###` with `{N min}` = a step with a minute chip.
- **The `{N min}` and `{demo N min}` chips in a lab must add up to the lab's Time.** `{stretch}` steps don't count. `check.py` enforces this.
- Number steps `Part.Step` (1.1, 1.2 …). The step id becomes `#step-1-1`.

## Inside a step

```markdown
Run `python desk.py sale 1`.

**You should see:** a line for lot `L-02` under **THE BOOKS**.

**Why:** the sale ran with everything you called genuine. Finance compared it with a correct run.
```

- UI labels in **bold**, commands and file names in `code`.
- One **You should see:** per step, naming the exact text or screen element. **Expected:** for exact output. **Why:** one or two sentences.

## Callouts (GitHub-alert syntax; title optional after the tag)

```markdown
> [!CONCEPT] Evidence
> A test that fails on the pull request as Quill sent it and passes on a correct version. Its expected value comes from the ticket, never from the code under review.

> [!PREDICT]
> How many of Quill's 31 tests will fail on PR-103? Decide, then run them.

> [!PROVED]
> 31 green tests and a $1,000 hole. A test written from the code agrees with the code.

> [!BLOCKED]
> If port 8470 is busy, the Viewing Room picks the next free one and prints its address.

> [!ATWORK]
> One per lab. A sourced fact or a sentence they can use at work on Monday.
```

Also: `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`. At most one callout per step besides the concept box. `[!CONCEPT]` boxes stay under 120 words with one concrete example from the lab.

## Quick check (one per Part, right after its key action)

````markdown
```quickcheck
Why did Quill's three new tests pass on a wrong premium?
- They were skipped :: All 31 ran (step 2.2).
+ Their expected values came from the code :: Right. A test written from the code agrees with the code (step 2.2).
- The ticket was unclear :: The ticket gives a worked example: $30,000 carries $7,000 (step 3.1).
```
````

First line = the question. `+` = correct, `-` = wrong; text after ` :: ` = the feedback shown after a click. Three options. Vary the correct position. Feedback names the step that teaches it.

## Quiz (four questions at the end of the lab)

````markdown
```quiz
1. Question one?
- wrong option :: why
+ right option :: why
- wrong option :: why
- wrong option :: why

2. Question two?
...
```
````

Blank line between questions. Four options each. Test a decision the learner will face at work, not recall of a label.

## Hints, challenges, solutions

```markdown
### Challenge A · Think: where did Quill's number come from?

The task in one or two sentences. Acceptance: exact, checkable.

<details><summary>Hint 1 · where to look</summary>

Text (blank lines around Markdown inside details).

</details>
<details><summary>Hint 2 · what to compare</summary>…</details>
<details><summary>Hint 3 · the nudge</summary>…</details>
<details><summary>Solution</summary>…</details>
```

`### Challenge A` / `### Challenge B` headings get the hazard-stripe style. Summaries containing "Hint" render amber, "Solution" green. Hint 3 never gives the answer. Never nest `<details>`.

## Checkpoint (end of a Part, optional)

```markdown
> [!CHECKPOINT]
> - [ ] `check 3` is green
> - [ ] `sale 3` shows clean books
```

Checkboxes are clickable and saved in the browser.

## Takeaways (required; reaching it marks the lab done)

```markdown
## Key takeaways

> [!TAKEAWAYS]
> - **Looks right is not right.** Ask for the test that would fail if it were wrong.
> - …
```

## Images

```markdown
![Alt text](images/shots/lab01-books.webp "Caption: what is marked, in one sentence.")
![Alt text](images/diagrams/lab03-cliff.svg "Caption.")
```

`images/shots/` get a dark monitor bezel and click-to-zoom; `images/diagrams/` render plain. Only real screenshots in `shots/`.

## Next line

End every lab with `**Next:** Lab N · Title, one line on what it adds.` The pager is automatic.

## Ticket and Quill bubbles, diffs, terminal output

````markdown
```ticket
LV-412 · From 1 March the buyer's premium is charged in bands…
```

```quill
Replaced the flat 25% with three bands. All 31 tests pass.
```

```diff
-    return percent(hammer_cents, RATE_BP)
+    for limit, rate in BANDS:
```

```text
  PASS  3. Your test fails on PR-103 as Quill sent it
```
````

Quote tickets, descriptions, diffs and output exactly as `python desk.py show N` prints them (transcripts are in `brief/runs/`). Use `text` for terminal output and `diff` for diffs (added and removed lines are coloured). Shorten a long diff with a line `...`, never by rewording.

## Experiments

`<div class="lab-toy" data-toy="hours"></div>` (Lab 7: pull requests a week × minutes each). `data-toy="eye"` is the home page's ten-second test. Add a new one in `docs/assets/site.js` only if it teaches the lab's main idea.
