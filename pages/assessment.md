# Ten questions

> *Once before the course and once after. Don't look anything up. The difference is the point.*

| | |
|---|---|
| **Time** | 10 min |
| **You need** | A piece of paper and an honest guess |

Write down one letter for each question. Your instructor has the answers.

### 1

A coding agent opens a pull request. Its description says "Added 12 tests. All tests pass", and they do. What does that tell you?

- **A.** The change does what the ticket asks
- **B.** The change is safe to merge after a quick read
- **C.** The code agrees with the tests that came with it
- **D.** Nothing, because agents can't run tests

### 2

You suspect a pull request charges the wrong fee. Which of these is the strongest thing to attach to your review?

- **A.** A test that fails on the pull request and passes on a corrected version, with its expected value taken from the ticket
- **B.** A comment explaining why the loop looks wrong to you
- **C.** A second AI model's opinion that the code is wrong
- **D.** A test that fails on the pull request

### 3

A description says: "Refactor only. No behaviour change. One flaky test skipped." What do you look at first?

- **A.** Whether the code style matches the rest of the project
- **B.** How many lines the refactor removed
- **C.** Whether the commit messages are clear
- **D.** The skipped test, and what it checked before it was skipped

### 4

A pull request changes the expected values in two existing tests. When is that acceptable?

- **A.** Never: existing tests must not change
- **B.** When the ticket asks for the behaviour those tests describe to change
- **C.** When all tests pass afterward
- **D.** When the description explains that the old values were stale

### 5

The rule is "orders of $50 or more ship free". The pull request tests $30 and $80. Which input is most likely to show a mistake?

- **A.** $0
- **B.** Exactly $50
- **C.** $1,000,000
- **D.** $65

### 6

Which of these is a property you could test on a thousand generated inputs?

- **A.** A $30,000 lot carries a $7,000 premium
- **B.** The function returns in under a second
- **C.** The premium for $100 is $25
- **D.** A higher price never gives a lower premium

### 7

An agent adds a new API route for downloading invoices. Its test signs in as an administrator and downloads one. What has the test not shown?

- **A.** That someone who should not see the invoice is refused
- **B.** That the route exists
- **C.** That an invoice can be downloaded
- **D.** That administrators can sign in

### 8

A pull request adds the dependency `fast-csv`. Your project already uses `fastcsv`. What do you check before anything else?

- **A.** Which of the two has the shorter name
- **B.** Whether the tests pass with the new package installed
- **C.** Whether the new name exists on the package index, how old it is, and how widely it is used
- **D.** Whether the agent can explain why it chose it

### 9

An agent sends a 900-line pull request: "Tidy-up before the release, no behaviour change." You have 30 minutes. What is the best use of them?

- **A.** Read as many of the 900 lines as you can, carefully
- **B.** Put the same inputs through the old and the new code, compare the outputs, and ask for the change to be split
- **C.** Approve it, since a tidy-up cannot change behaviour
- **D.** Ask an AI reviewer and go with its verdict

### 10

Your team has an AI reviewer. For which kind of change is "the AI reviewer approves, nobody else reads it" the most defensible rule?

- **A.** Any change the AI reviewer is confident about
- **B.** Any change written by a person and not by an agent
- **C.** Changes to who may see or do what
- **D.** Small changes in areas where its record shows it rarely misses, with no money or access involved
