# Larkspur & Vane · the Authentication Desk

Quill, a coding agent, opens pull requests against the auction house's bidding system. You decide which ones hang in Friday's sale.

```
python desk.py doctor     check this laptop
python desk.py open WORD  open the sealed answers (your instructor has the class word)
python desk.py start      open the Viewing Room (leave this window open)
python desk.py queue 1    the pull requests for Lab 1
python desk.py help
```

Use `python3` instead of `python` if your machine needs it. Python 3.9 or newer, nothing to install, no network.

| Folder | What it is | Touch it? |
|---|---|---|
| `review/` | your tests, scripts and calls | Yes, this is yours |
| `house/`, `tests/` | the code that is checked out right now | Read it. `python desk.py checkout` rewrites it |
| `queue/` | the pull requests, one file each | Read only |
| `vault/` | the desk's own machinery and the sealed answers | Read only |
| `data/` | your seals and last sale, made when you run something | `python desk.py reset` empties it |

Everything here is fictional: the auction house, the people, the lots, the packages on the index.
