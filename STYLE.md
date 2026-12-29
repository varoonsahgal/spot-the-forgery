# Writing rules for Spot the Forgery

Who reads this: a developer, tech lead or QA engineer in a live class, on a second monitor, typing in a terminal and an editor while reading. They skim. Every sentence earns its place. Components and syntax: `COMPONENTS.md`.

## Voice
- Plain, direct, specific. Sentences under about 22 words. One idea per paragraph. Active voice.
- Theme voice (Larkspur & Vane, the auction house) only in titles, story beats and takeaways. Instructions stay plain.
- No filler, no hype adjectives, no rhetorical questions in body text. Put a thing where it is used, never "see above".
- One everyday analogy per hard idea (a provenance file for a pull-request description, a raking light for a boundary test).

## Steps
- Each step reads on its own: which file or command, then one bold **You should see:**, then one **Why:** of two sentences at most.
- Explain every term where it first appears (`[!CONCEPT]`), with an example from this lab.
- The student's test or script is never on the page. The page says what it must prove and which traps to avoid. The hint ladder and the inspection do the rest. A catch-up word rescues anyone who is stuck.
- Never say on the page whether a pull request is forged before the step in which the student proves it. A lab page may name the forgeries of an earlier lab, never of a later one.

## Exercises
- Guided, then challenge, then break-fix where it fits. Never copy-paste only.
- Never show the cause of a forgery before the attempt. Hints point at where to look and what to compare.
- Solo only. The kit supplies everything.
- No text references a future lab, except the `Next:` line.

## Facts and honesty
- Every number and every output comes from a real run of the kit. Transcripts are in `brief/runs/`. Re-run `tools/make_queue.py` and `tools/verify_kit.py` (kept out of the public repo, because they contain the answers) after any change to the kit, then rebuild the zip with `tools/build_kit.py`.
- Outside facts carry a source link. If a source can't be opened, the claim goes.
- No client names. Larkspur & Vane, Quill, Monocle and the cast only. Real tools (GitHub Copilot, Claude Code and so on) appear only in `[!ATWORK]` boxes and the resources page, with a source and a date.
- Words: a pull request is **genuine** or a **forgery**. A student **calls** it. **Evidence** is a test that fails on the pull request as sent and passes on a correct version. The check is the **inspection**; a green one earns a **seal**.

## Quick checks, quizzes, challenges
- One quick check per Part, right after its key action. Three options, asks *why*. Vary the position of the right one.
- Quiz: four questions, four options, decisions at work. Feedback names the step.
- Two challenges per lab: **A · Think** and **B · Build**. Three hints, no answer in hint 3, then a collapsed solution.

## Don't break
- The header table shape, the `{N min}` chips (they sum to the lab's Time), file names in `docs/downloads/`.
