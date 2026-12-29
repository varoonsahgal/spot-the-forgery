# review/

Everything you write goes in this folder. The rest of the kit is read-only.

| File | Lab | What it is |
|---|---|---|
| `calls.json` | all | Your calls. Written by `python desk.py call`. |
| `test_*.py` | 1 to 5 | Your evidence: tests that fail on a forgery and pass on a correct version. |
| `triage.py` | 2 | Flags for a pull request, from its diff. |
| `deps.py` | 5 | A verdict on one new dependency. |
| `golden.py` | 6 | Same inputs through old and new code. |
| `policy.py` | 7 | Which pull request goes to which kind of review. |
| `night/` | 8 | Your evidence on Sale Night. |
