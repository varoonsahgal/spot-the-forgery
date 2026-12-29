# Spot the Forgery: Reviewing AI-Written Code

A two-day, hands-on course for the person whose name goes on the merge. A coding agent sends pull requests to a fictional auction house. They are tidy, tested and well described, and some of them are wrong. Students learn to say which, and to prove it with a test.

**Course site:** https://varoonsahgal.github.io/spot-the-forgery/

- 8 solo labs, offline, Python 3.9 or newer, nothing to install, no AI licence and no cost
- 24 pull requests with planted defects, a sale that shows the damage in dollars, and a scored final where every student gets a different set
- Slides, a printable cheat sheet, a glossary with sources, a pre and post quiz

The kit's answer data and catch-up packs are encrypted. They open with a class word that the instructor gives out, so the labs can only be played in a class.

| Folder | What it holds |
|---|---|
| `docs/` | the published site |
| `labs/`, `pages/` | the Markdown it is built from |
| `lab-kit/larkspur/` | the students' project, also in `docs/downloads/` as a zip |
| `tools/` | build and check scripts |

Build: `cd tools && npm install && npm run build`, then `python3 tools/check.py docs`.

Larkspur & Vane, Quill, Monocle, their people and their package index are fictional.
