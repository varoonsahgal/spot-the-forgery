# Before class

> *Ten minutes this week, so that nobody is stuck at the door at 09:05.*

| | |
|---|---|
| **Time** | 10 min |
| **You need** | The laptop or VM you will use in class |
| **You'll leave with** | The word **Ready** on your screen |

You need Python 3.9 or newer, a browser and any code editor. There is nothing else to install: no packages, no cloud account, no AI licence. After the download, the labs work without internet.

## Four steps

### 1 · Check Python {2 min}

Open a terminal. On Windows that's **PowerShell**. On a Mac it's **Terminal**.

```
python --version
```

**You should see:** `Python 3.9` or a higher number.

If the command isn't found, or the number starts with 2, try `python3 --version`. If that one works, type `python3` wherever a lab says `python`. If neither works, install Python from [python.org](https://www.python.org/downloads/). On Windows, tick **Add python.exe to PATH** in the first window of the installer.

### 2 · Get the lab kit {3 min}

1. Download <a href="downloads/larkspur.zip">larkspur.zip</a>.
2. Unzip it into a folder you can find again, such as your home folder. On Windows, right-click the file and choose **Extract All**. Don't work inside the zip.
3. In the terminal, go into the folder:

```
cd larkspur
```

**You should see:** the file `desk.py` when you type `dir` (Windows) or `ls` (Mac, Linux).

**Why:** every command in the course starts with `python desk.py`, and it only works in this folder.

### 3 · Ask the doctor {2 min}

```
python desk.py doctor
```

**You should see:** five lines ending in `ok`, then `Ready.`

```text
  Python 3.11.8                             ok
  Kit files: 24 pull requests in the queue  ok
  Sealed answers: closed until class        ok
  Tests on main: 28 ran, 0 failed           ok
  This folder can be written to             ok

  Ready.
```

Your Python number may differ. The answers stay sealed until your instructor gives out the class word in Lab 1.

### 4 · Open the Viewing Room {3 min}

```
python desk.py start
```

**You should see:** a page in your browser at `http://127.0.0.1:8470`, with a green wall of six gold frames.

Leave this terminal open. To stop the Viewing Room, press <kbd>Ctrl</kbd> + <kbd>C</kbd> in it. Stop it now: class starts from a clean desk.

## If something goes wrong

| You see | Do this |
|---|---|
| `python` is not recognized | Try `python3`, or `py` on Windows. If none works, install Python |
| Can't open file `desk.py` | You're in the wrong folder. `cd` into `larkspur`. Some unzip tools make a folder inside a folder |
| The page doesn't open by itself | Copy the address the terminal printed into your browser |
| The address ends in 8471 or higher | Port 8470 was busy, so the Viewing Room took the next free one. That is fine |
| `This folder can be written to` says NO | Move the `larkspur` folder somewhere you own, such as your home folder |
| `The answers are still sealed` | That is right before class. Only `doctor` and `start` work until Lab 1 |
| Anything else | Send your instructor a screenshot of `python desk.py doctor` before class |

> [!TIP]
> Two windows side by side work best: this site in one, your editor and terminal in the other.

## What you should know already

- **Basic Python:** functions, lists, dictionaries, `if`, `for`. You will read more code than you write.
- **What a test is.** The labs use `unittest` from the standard library. If you can write `self.assertEqual(a, b)`, you know enough.
- **What a pull request is:** a proposed change that somebody approves before it is merged. Lab 1 explains it in one box.

You don't need to have used a coding agent, and you don't need Git on your laptop.

## Words you will use every hour

| Command | What it does |
|---|---|
| `python desk.py queue 1` | Lists the pull requests for Lab 1, with your calls |
| `python desk.py show 103` | Prints a ticket, Quill's description and the diff |
| `python desk.py call 103 forgery` | Records your call: `genuine` or `forgery` |
| `python desk.py test review/test_premium.py` | Runs one of your own test files |
| `python desk.py sale 1` | Holds Friday's sale with everything you called genuine |
| `python desk.py check 1` | The inspection for Lab 1 |
| `python desk.py reset` | Forgets calls and seals. Your files in `review/` stay |
| `python desk.py help` | Lists everything |

**Next:** [Lab 1 · The Signature Looks Right](lab01.html), together, on the first morning.
