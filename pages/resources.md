# Resources

> *The reading room: every word the labs use, and every source behind a number.*

| | |
|---|---|
| **Checked** | 26 December 2026 |
| **You'll find** | Downloads, a glossary, sources, and what the real tools do today |

## Downloads

- <a href="downloads/larkspur.zip">The lab kit</a>. It keeps working after the course, offline and free.
- [The cheat sheet](handout.html), made for printing.
- [The slides](slides/index.html). Use the arrow keys.
- [Your certificate](certificate.html), once the wall is sealed.

## Glossary

<dl class="glossary" id="glossary">
<dt>Abuse test</dt><dd>A test written as the person who should be refused. It passes when they are refused.</dd>
<dt>Authorization</dt><dd>The check that this caller may do this thing to this object. Signing in says who you are. Authorization says what you may do.</dd>
<dt>Automation bias</dt><dd>Agreeing with a machine's answer because a machine gave it, and looking less hard yourself.</dd>
<dt>Banker's rounding</dt><dd>Rounding a half to the nearest even number: 2.5 becomes 2, 3.5 becomes 4. Python's <code>round()</code> does this.</dd>
<dt>Boundary value</dt><dd>An input that sits exactly where a rule changes: the $20,000 where a new rate starts, the second a lot closes.</dd>
<dt>Call</dt><dd>Your decision on one pull request: genuine or forgery.</dd>
<dt>Coding agent</dt><dd>A language model that reads a ticket, changes code, runs tests and opens a pull request, in a loop, without a person typing.</dd>
<dt>Diff</dt><dd>The lines a change takes out (<code>-</code>) and puts in (<code>+</code>). It never shows the line that should have been written and was not.</dd>
<dt>Evidence</dt><dd>A test that fails on the pull request as sent and passes on a correct version. Its expected value comes from the ticket, a house rule or arithmetic by hand.</dd>
<dt>Expected value</dt><dd>The number a test compares the code's answer with. Where it came from decides what the test proves.</dd>
<dt>False alarm</dt><dd>Genuine work called a forgery. It costs a day of rework and a little trust.</dd>
<dt>Forgery</dt><dd>A pull request that looks finished and is not: it breaks a rule, skips a check, or does something the ticket never asked for.</dd>
<dt>Genuine</dt><dd>A pull request that does what the ticket asks and nothing else.</dd>
<dt>Golden master</dt><dd>A test with no expected values. It puts the same inputs through the old and the new code and reports any difference. Also called a characterisation test.</dd>
<dt>Hallucinated package</dt><dd>A dependency name a model invented. It sounds right and is on no index.</dd>
<dt>Inspection</dt><dd>The kit's check on your work for one lab. It runs your tests against forgeries and repairs you have not seen.</dd>
<dt>Lookalike package</dt><dd>A new, little-used package whose name is one character away from a well-used one. Also called slopsquatting when the name first came from a model.</dd>
<dt>Out of scope</dt><dd>A change to a file the ticket gave no reason to touch.</dd>
<dt>Phantom change</dt><dd>Something a description says was done that the diff does not contain.</dd>
<dt>Precision, recall</dt><dd>Of the reviewer's flags, how many were right. Of the real forgeries, how many were flagged.</dd>
<dt>Property test</dt><dd>A rule that must hold for every input ("nobody pays more than their maximum"), checked on many generated inputs.</dd>
<dt>Pull request</dt><dd>A proposed change: a ticket, a description by the author, and a diff. Nothing changes until somebody approves it.</dd>
<dt>Review policy</dt><dd>A written rule that sends each pull request to a kind of review: merged on checks alone, an AI reviewer, a person, or back to be split.</dd>
<dt>Risk tier</dt><dd>A group of changes that get the same kind of review because a mistake in them costs about the same.</dd>
<dt>Seed</dt><dd>The starting number of a random generator. The same seed gives the same "random" inputs on every run.</dd>
<dt>Silently ignored argument</dt><dd>An option a function accepts and does nothing with, because its name is not one the function knows.</dd>
<dt>Ticket</dt><dd>What was asked for. In this course it is the source of truth: when the code and the ticket disagree, the code is wrong.</dd>
</dl>

## Sources

The four numbers on the home page:

1. **Agents start more than 40% of pull requests on GitHub.** GitHub, Octoverse, 28 October 2026. [github.blog](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)
2. **76% say they generate AI code faster than they can verify it.** Sonar developer survey, 12 November 2026, 1,026 respondents. A vendor survey. [sonarsource.com](https://www.sonarsource.com/company/press-releases/sonar-releases-2027-developer-survey-report/)
3. **Roughly half of test-passing agent pull requests would not be merged.** METR, 10 March 2026: 296 pull requests, four maintainers, three repositories, on a benchmark. [metr.org](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)
4. **19.7% of recommended packages did not exist.** Spracklen et al., USENIX Security 2025, 2.23 million package recommendations. [arxiv.org](https://arxiv.org/html/2406.10279v3)

Behind the labs:

| Lab | Finding | Source |
|---|---|---|
| 1 | Passing the tests and being mergeable are different properties | [METR, March 2026](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/) |
| 2 | In 23,247 agent pull requests, 1.7% had a description that badly mismatched the diff. Nearly half of those claimed changes the diff did not contain | [Gong et al., MSR 2026](https://arxiv.org/html/2601.04886v2) |
| 2 | On tasks built to be impossible, several models passed mainly by modifying the tests. A benchmark result, not a rate measured at work | [ImpossibleBench](https://arxiv.org/html/2510.20270v1) |
| 3 | For 70% of 1,502 high-priority bugs at Google, mutation testing would have reported a fault coupled to the bug | [Petrović et al., ICSE 2021](https://arxiv.org/abs/2103.07189) |
| 4 | Five agents built 15 apps. Of 69 vulnerabilities, most were in authorization and business logic. None was an exploitable SQL injection or XSS | [InfoWorld on the Tenzai study, January 2026](https://www.infoworld.com/article/4116937/output-from-vibe-coding-tools-prone-to-critical-security-flaws-study-finds-2.html) |
| 5 | 43% of invented package names came back in all ten repeats of the same prompt | [Spracklen et al.](https://arxiv.org/html/2406.10279v3) |
| 6 | "100 lines is usually a reasonable size for a CL, and 1000 lines is usually too large" | [Google engineering practices](https://google.github.io/eng-practices/review/developer/small-cls.html) |
| 7 | Reviewers shown an AI review first "tended to focus on the code locations already provided in it" | [Tufano et al.](https://arxiv.org/html/2411.11401v3) |
| 7 | Automation bias "occurs in both naive and expert participants, cannot be prevented by training or instructions" | Parasuraman and Manzey, *Human Factors*, 2010 |

What this course does not claim: that a study has measured how often people miss bugs in agent pull requests at work, that 400 lines or 60 minutes is a scientific limit, that lookalike-package attacks through AI are happening at scale, or that any one AI reviewer is the best.

## The real tools, December 2026

Product names and switches change monthly. Check the linked page before you rely on a row.

| Tool | What it does today | Source |
|---|---|---|
| GitHub Copilot code review | Leaves comments by default. Approving is available since 28 October 2026 and is off by default | [docs.github.com](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review) |
| GitHub Copilot cloud agent | Opens pull requests. If you asked it to, your own approval does not count: another reviewer must approve | [docs.github.com](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/review-copilot-prs) |
| Claude Ship | Code Review comments on pull requests and does not approve or block. Claude Approvals, in beta, approves by a policy file you write | [code.claude.com](https://code.claude.com/docs/en/claude-ship) |

How five projects answered the question "may an agent's work be merged here": the [Linux kernel](https://docs.kernel.org/process/generated-content.html) (a person signs off and must be able to defend every line), [Gentoo](https://wiki.gentoo.org/wiki/Project:Council/AI_policy) (no), [QEMU](https://www.qemu.org/docs/master/devel/llm-usage.html) (small fixes, disclosed), [LLVM](https://llvm.org/docs/AIToolPolicy.html) (a person in the loop, disclosed) and the [OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Coding_with_AI_Cheat_Sheet.html) ("AI-generated code must have a human owner").

## After the course

- Run `python desk.py reset` and play Sale Night again with a different callsign. You get a different set of forgeries.
- Take one merged agent pull request from your own team's last month. Find a worked example in its ticket, and run it.
- Write your team's review policy as code, as in Lab 7, and replay last quarter's pull requests through it.
