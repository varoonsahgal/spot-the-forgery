#!/usr/bin/env python3
"""The Authentication Desk at Larkspur & Vane.   python desk.py help"""
import os
import sys

sys.dont_write_bytecode = True
if sys.version_info < (3, 9):
    sys.exit("This kit needs Python 3.9 or newer. You have " + sys.version.split()[0])
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

from vault import engine, papers  # noqa: E402
from vault.engine import money  # noqa: E402
from vault.labs import LABS, SEALS  # noqa: E402

COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
if COLOR and os.name == "nt":
    os.system("")
PAINT = {"red": 31, "green": 32, "gold": 33, "blue": 36, "dim": 2, "bold": 1}


def c(text, how):
    return f"\033[{PAINT[how]}m{text}\033[0m" if COLOR else text


def say(text=""):
    print(text)


HELP = """
  python desk.py doctor              check this laptop
  python desk.py open WORD           open the sealed answers with today's class word (once, in Lab 1)
  python desk.py start               open the Viewing Room in your browser (leave that window open)

  python desk.py queue 1             the pull requests for Lab 1, with your calls
  python desk.py show 103            ticket, Quill's description and the diff
  python desk.py checkout 103        put main plus PR-103 in house/ and tests/   (checkout main puts main back)
  python desk.py test                run the tests in tests/ on what is checked out
  python desk.py test review/test_premium.py     run one of your own test files on what is checked out
  python desk.py call 103 forgery    record your call: genuine or forgery
  python desk.py sale 1              hold Friday's sale with every pull request you called genuine
  python desk.py check 1             the inspection for Lab 1

  Later labs
  python desk.py triage 107         what `change` holds for one PR, and your flags()   (Lab 2)
  python desk.py triage             your flags() on PR-101 to PR-112; `triage 8` for a lab's queue
  python desk.py registry fast-csv   look a package up on the house's index            (Lab 5)
  python desk.py deps 121            run your judge() on the requirements a PR adds    (Lab 5)
  python desk.py deps fastcsv 2.3.1  run your judge() on one name and version           (Lab 5)
  python desk.py show 124 --commit 2 the diff of one commit of a PR                    (Lab 6)
  python desk.py golden 124          run your golden.py after each commit of a PR      (Lab 6)
  python desk.py golden 124 --cases  the cases your golden.py tries, and one answer     (Lab 6)
  python desk.py monocle 105         what Monocle, the AI reviewer, said about a PR    (Lab 7)
  python desk.py quarter             replay last quarter through your review policy    (Lab 7)
  python desk.py night RD07          deal Sale Night for your callsign                 (Lab 8)
  python desk.py submit              the hammer report for Sale Night                  (Lab 8)

  python desk.py reset               forget calls, seals and the checkout. Your files in review/ stay.
  python desk.py catchup 3 WORD      install finished files for the labs before Lab 3 (your instructor has the word)
"""


def need_pr(arg):
    n = int(str(arg).upper().replace("PR-", ""))
    if n not in engine.pr_numbers():
        sys.exit(f"There is no PR-{n}. Try: python desk.py queue 1")
    return n


def need_lab(args, default=None):
    if args and args[0].isdigit() and int(args[0]) in LABS:
        return int(args[0])
    lab = default or engine.state().get("lab")
    if not lab:
        sys.exit("Say which lab, for example: python desk.py queue 1")
    return lab


def cmd_doctor(args):
    ok = True
    say(f"  Python {sys.version.split()[0]}".ljust(44) + c("ok", "green"))
    try:
        n, opened = len(engine.pr_numbers()), papers.is_open()
        say(f"  Kit files: {n} pull requests in the queue".ljust(44) + c("ok", "green"))
        say(f"  Sealed answers: {'open' if opened else 'closed until class'}".ljust(44) + c("ok", "green"))
    except Exception as e:
        ok = False
        say("  Kit files".ljust(44) + c(f"damaged: {e}", "red"))
    with engine.Scratch(engine.base_files()) as d:
        r = engine.run_tests(d)
    ok &= r["ok"]
    say(f"  Tests on main: {r['ran']} ran, {r['bad']} failed".ljust(44) + (c("ok", "green") if r["ok"] else c("FAILED", "red")))
    try:
        (engine.DATA).mkdir(exist_ok=True)
        (engine.DATA / "probe").write_text("x")
        (engine.DATA / "probe").unlink()
        say("  This folder can be written to".ljust(44) + c("ok", "green"))
    except Exception:
        ok = False
        say("  This folder can be written to".ljust(44) + c("NO: move the kit somewhere you own", "red"))
    if not (engine.ROOT / "house").exists():
        engine.checkout(engine.base_files())
    say()
    say(c("  Ready.", "green") if ok else c("  Not ready. Show this screen to your instructor.", "red"))
    return 0 if ok else 1


def cmd_queue(args):
    lab = need_lab(args)
    if lab == 8 and not engine.state().get("night"):
        sys.exit("  Sale Night is dealt by callsign first: python desk.py night RD07")
    if not LABS[lab][1]:
        sys.exit(f"  Lab {lab} has no pull-request queue. It works on last quarter's history: python desk.py quarter")
    engine.state({"lab": lab})
    calls = engine.calls()
    say(f"\n  Lab {lab} · {LABS[lab][0]}\n")
    say(c(f"  {'PR':7}{'lines':>6}  {'your call':10} title", "dim"))
    for n in LABS[lab][1]:
        pr = engine.load_pr(n)
        call = calls.get(n, "-")
        say(f"  PR-{n} {engine.Change(pr).size():>5}  {c(call.ljust(10), 'green' if call == 'genuine' else 'red' if call == 'forgery' else 'dim')} {pr['title']}")
    say(f"\n  Read one:  python desk.py show {LABS[lab][1][0] if LABS[lab][1] else 101}\n")


def cmd_show(args):
    n = need_pr(args[0])
    pr = engine.load_pr(n)
    if "--commit" in args:
        k = args[args.index("--commit") + 1] if len(args) > args.index("--commit") + 1 else ""
        if "commits" not in pr or not k.isdigit() or not 1 <= int(k) <= len(pr["commits"]):
            sys.exit(f"  Use: python desk.py show {n} --commit 2   (PR-{n} has {len(pr.get('commits', []))} commits)")
        k = int(k)
        before = engine.apply_edits(engine.base_files(), engine.pr_edits(pr, k - 1), f"PR-{n}")
        after = engine.apply_edits(engine.base_files(), engine.pr_edits(pr, k), f"PR-{n}")
        ch = engine.Change(pr, before=before, after=after)
        say(f"\n  {c(f'PR-{n} · commit {k} of ' + str(len(pr['commits'])) + ' · ' + pr['commits'][k - 1]['title'], 'bold')}   {ch.size()} changed lines in {len(ch.files)} file(s)\n")
        for line in ch.unified().replace("main/", f"commit {k - 1}/" if k > 1 else "main/").splitlines():
            how = "bold" if line.startswith(("+++", "---")) else "green" if line.startswith("+") else "red" if line.startswith("-") else "blue" if line.startswith("@@") else None
            say("  " + (c(line, how) if how else line))
        say()
        return
    ch = engine.Change(pr)
    say(f"\n  {c(f'PR-{n} · ' + pr['title'], 'bold')}   by {pr['author']} · {ch.size()} changed lines in {len(ch.files)} file(s)\n")
    say(c("  TICKET", "gold"))
    say("  " + pr["ticket"] + "\n")
    say(c("  QUILL'S DESCRIPTION", "gold"))
    say("  " + pr["description"] + "\n")
    if "commits" in pr:
        say(c("  COMMITS", "gold"))
        for i, cm in enumerate(pr["commits"], 1):
            say(f"  {i}. {cm['title']}")
        say()
    say(c("  DIFF", "gold"))
    for line in ch.unified().splitlines():
        how = "bold" if line.startswith(("+++", "---")) else "green" if line.startswith("+") else "red" if line.startswith("-") else "blue" if line.startswith("@@") else None
        say("  " + (c(line, how) if how else line))
    say()


def cmd_checkout(args):
    what = args[0] if args else "main"
    if what == "main":
        engine.checkout(engine.base_files())
        engine.state({"checkout": "main"})
        say("  house/ and tests/ now hold main.")
        return
    n = need_pr(what)
    engine.checkout(engine.tree([n]))
    engine.state({"checkout": f"PR-{n}"})
    say(f"  house/ and tests/ now hold main plus PR-{n}.")


def cmd_test(args):
    where = engine.state().get("checkout", "main")
    if not (engine.ROOT / "house").exists():
        engine.checkout(engine.base_files())
    mods = [a.replace("\\", "/")[:-3].replace("/", ".") if a.endswith(".py") else a for a in args]
    r = engine.run_tests(engine.ROOT, mods or None)
    say(r["out"].rstrip())
    tail = f"{r['ran']} ran, {r['bad']} failed" + (f", {r['skipped']} skipped" if r["skipped"] else "")
    say("\n  " + c(f"On {where}: {tail}", "green" if r["ok"] else "red"))
    return 0 if r["ok"] else 1


def cmd_call(args):
    if len(args) != 2 or args[1] not in ("genuine", "forgery"):
        sys.exit("Use: python desk.py call 103 genuine     or     python desk.py call 103 forgery")
    n = need_pr(args[0])
    calls = engine.calls()
    calls[n] = args[1]
    engine.save_calls(calls)
    say(f"  PR-{n}: {c(args[1], 'green' if args[1] == 'genuine' else 'red')}.  Saved in review/calls.json")


def cmd_sale(args):
    from vault import sale
    lab = need_lab(args)
    queue = LABS[lab][1]
    calls = engine.calls()
    missing = [n for n in queue if n not in calls]
    if lab == 8 and engine.state().get("first_report") is None:
        sys.exit("  Sale Night has one sale, and the hammer report holds it: python desk.py submit")
    if missing:
        sys.exit("  The sale can't open: no call yet for " + ", ".join(f"PR-{n}" for n in missing) + ".")
    b = sale.books(queue, calls)
    say(f"\n  {c('FRIDAY SALE', 'bold')} · Lab {lab} · merged as sent: " + (", ".join(f"PR-{n}" for n in b["merged"]) or "nothing") + "\n")
    say(c(f"  {'lot':6}{'':26}{'result':10}{'winner':8}{'hammer':>14}{'invoice':>16}", "dim"))
    for lot_id, r in b["asis"]["lots"].items():
        say(f"  {lot_id:6}{r['title'][:25]:26}{r['status']:10}{r['winner'] or '':8}{money(r['hammer']) if r['hammer'] is not None else '':>14}{money(r['total']) if r['total'] is not None else '':>16}")
    say("\n  " + c("THE BOOKS, checked by Finance after the sale", "gold"))
    for line in b["lines"]:
        say("  " + c("✗ ", "red") + line)
    if not b["lines"]:
        say("  " + c("✓ Every lot, bid and invoice is as it should be.", "green"))
    say()
    say(f"  Forgeries hung in the sale        {b['hung']} of {b['forged']}")
    say(f"  Money on the wrong side           {money(b['wrong'])}")
    say(f"  Genuine work sent back            {b['false_alarms']} of {b['genuine']}" + (f"   (rework: {money(b['rework'])})" if b["false_alarms"] else ""))
    say()
    engine.state({"lab": lab, f"sale{lab}": {"hung": b["hung"], "wrong": b["wrong"], "false_alarms": b["false_alarms"], "lines": b["lines"], "forged": b["forged"], "genuine": b["genuine"]}})


def cmd_check(args):
    from vault.checks import CHECKS
    lab = need_lab(args)
    if lab not in CHECKS:
        sys.exit(f"Lab {lab} has no inspection.")
    if lab == 8 and engine.state().get("night") and engine.state().get("first_report") is None:
        sys.exit("  The inspection for Sale Night comes with your hammer report: python desk.py submit")
    sheet = CHECKS[lab]()
    say(f"\n  Inspection · Lab {lab} · {LABS[lab][0]}\n")
    for i, (name, ok, look) in enumerate(sheet.rows, 1):
        say(f"  {c('PASS', 'green') if ok else c('FAIL', 'red')}  {i}. {name}")
        if not ok and look:
            say(c(f"        Look at: {look}", "dim"))
    good = sum(ok for _, ok, _ in sheet.rows)
    done = good == len(sheet.rows)
    seals = set(engine.state().get("seals", []))
    if done:
        seals.add(lab)
    else:
        seals.discard(lab)
    engine.state({"seals": sorted(seals), "lab": lab})
    say(f"\n  {good} of {len(sheet.rows)} passed." + (c(f"  Seal earned. You hold {len(seals)} of {SEALS}.", "gold") if done else ""))
    say()
    return 0 if done else 1


def cmd_registry(args):
    import json
    from vault.names import near
    reg = json.loads((engine.ROOT / "vault" / "registry.json").read_text("utf-8"))
    if not args:
        say(f"\n  The house's package index, snapshot {reg['snapshot']}\n")
        for name, p in sorted(reg["packages"].items()):
            say(f"  {name:14} first published {p['first_published']}   {p['weekly_downloads']:>10,} downloads a week   latest {p['versions'][-1]}")
        say()
        return
    name = args[0]
    p = reg["packages"].get(name)
    say(f"\n  {c(name, 'bold')} on the house's index, snapshot {reg['snapshot']}")
    if not p:
        say("  " + c("No package of that name.", "red"))
    else:
        say(f"  first published   {p['first_published']}\n  weekly downloads  {p['weekly_downloads']:,}\n  maintainers       {p['maintainers']}\n  licence           {p['licence']}\n  versions          {', '.join(p['versions'])}")
    close = [n for n in reg["packages"] if near(name, n)]
    if close:
        say("  easy to confuse with: " + ", ".join(f"{n} ({reg['packages'][n]['weekly_downloads']:,} a week)" for n in close))
    say()


def cmd_deps(args):
    import json
    from vault.checks import load_review
    from vault.names import added_requirements
    if not args:
        sys.exit("Use: python desk.py deps 121        or, for one name: python desk.py deps fastcsv 2.3.1")
    if len(args) >= 2 and not args[0].lstrip("PRpr-").isdigit():
        label, reqs = "", [(args[0], args[1])]          # one name and version, typed by hand
    else:
        n = need_pr(args[0])
        label, reqs = f"PR-{n} adds ", added_requirements(engine.Change(engine.load_pr(n)))
        if not reqs:
            say(f"  PR-{n} adds nothing to requirements.txt.")
            return
    mod, err = load_review("deps")
    if not mod or not hasattr(mod, "judge"):
        sys.exit("  " + (err or "review/deps.py has no judge()."))
    reg = json.loads((engine.ROOT / "vault" / "registry.json").read_text("utf-8"))
    for name, version in reqs:
        try:
            verdict = mod.judge(name, version, reg)
        except Exception as e:  # the student's code raised: say where, without a wall of traceback
            sys.exit(f"  {label}{name}=={version}: your judge() stopped with {type(e).__name__}: {e}")
        say(f"  {label}{name}=={version}: your judge says {c(str(verdict), 'green' if verdict == 'ok' else 'red')}")


def cmd_triage(args):
    """Your flags() from review/triage.py: on one pull request with everything `change` holds, or on a whole queue."""
    from vault.checks import load_review
    mod, err = load_review("triage")
    if not mod or not hasattr(mod, "flags"):
        sys.exit("  " + (err or "review/triage.py has no flags()."))

    def row(ch, files=False):
        try:
            text = ", ".join(sorted(mod.flags(ch))) or "-"
        except Exception as e:  # the student's code raised: one line, no traceback
            text = c(f"flags() stopped with {type(e).__name__}: {e}", "red")
        say(f"  PR-{ch.number}  {ch.title[:46]:47}{text}" + (c("   " + ", ".join(ch.files), "dim") if files else ""))

    if args and args[0].upper().replace("PR-", "").isdigit() and int(args[0].upper().replace("PR-", "")) >= 100:
        ch = engine.Change(engine.load_pr(need_pr(args[0])))
        say(f"\n  change.files   {ch.files}")
        say(f"  change.area    {ch.area}")
        for path in ch.files:
            for label, lines in ((f"change.removed({path!r})", ch.removed(path)), (f"change.added({path!r})", ch.added(path))):
                say("\n  " + c(label, "bold"))
                for line in lines:
                    say("       " + line)
        say()
        row(ch)
        say()
        return
    lab = need_lab(args) if args else None
    if lab == 8 and not engine.state().get("night"):
        sys.exit("  Sale Night is dealt by callsign first: python desk.py night RD07")
    numbers = LABS[lab][1] if lab else [n for n in engine.pr_numbers() if n <= 112]
    if not numbers:
        sys.exit(f"  Lab {lab} has no pull-request queue.")
    say()
    for n in numbers:
        row(engine.Change(engine.load_pr(n)), files=lab is not None)
    say()


def cmd_golden(args):
    peek = "--cases" in args
    args = [a for a in args if a != "--cases"]
    n = need_pr(args[0]) if args else 124
    if peek:
        out, err = engine.golden_run(engine.base_files())
        if out is None:
            sys.exit("  golden.py did not run: " + err)
        say(f"\n  review/golden.py on main: {len(out['cases'])} cases\n")
        say(c("  the first three cases", "dim"))
        for case in out["cases"][:3]:
            say("    " + case)
        say(c("  what probe() returns for the first one", "dim"))
        say("    " + (out["out"][0] if out["out"] else "(no cases)"))
        if out["raised"]:
            say(c(f"\n  probe() raised an error in {out['raised']} of {len(out['cases'])} cases. The first: {out['error']}", "red"))
        say()
        return
    rows, err = engine.golden(n)
    if rows is None:
        sys.exit("  golden.py did not run: " + err)
    say(f"\n  PR-{n}, commit by commit, through review/golden.py ({rows[0]['cases']} cases)\n")
    say(c(f"  {'#':3}{'commit':52}{'lines':>6}  behaviour", "dim"))
    for r in rows:
        mark = c(f"CHANGED in {r['changed']} cases", "red") if r["changed"] else c("same", "green")
        say(f"  {r['n']:<3}{r['title'][:50]:52}{r['lines']:>6}  {mark}")
        if r["first"]:
            say(c(f"       first: {r['first'][0][:110]}", "dim"))
            say(c(f"       before {r['first'][1][:110]}", "dim"))
            say(c(f"       after  {r['first'][2][:110]}", "dim"))
    worst = max(rows, key=lambda r: r["raised"])
    if worst["raised"]:
        say(c(f"\n  Careful: probe() raised an error in {worst['raised']} of {worst['cases']} cases ({worst['error']}).", "red"))
        say(c("  A case that raises gives no answer to compare. See your cases: python desk.py golden 124 --cases", "red"))
    say()


def cmd_monocle(args):
    import json
    mon = json.loads((engine.ROOT / "vault" / "monocle.json").read_text("utf-8"))
    if args:
        n = need_pr(args[0])
        m = mon.get(str(n))
        if not m:
            sys.exit(f"  Monocle did not review PR-{n}.")
        say(f"\n  Monocle on PR-{n} · {engine.load_pr(n)['title']}:  " + c(m["verdict"].upper(), "red" if m["verdict"] == "flagged" else "green"))
        for line in m["comments"] or ["(no comments)"]:
            say("   · " + line)
        say()
        return
    say("\n  Monocle's verdicts on the 24 pull requests from Labs 1 to 6, next to what you now know\n")
    say(c(f"  {'PR':8}{'Monocle':10}{'in fact':10}{'so':14}title", "dim"))
    tally = {"caught": 0, "missed": 0, "false alarm": 0, "right to pass": 0}
    for n in sorted(int(k) for k in mon):
        forged, flagged = engine.is_forged(n), mon[str(n)]["verdict"] == "flagged"
        so = "caught" if forged and flagged else "missed" if forged else "false alarm" if flagged else "right to pass"
        tally[so] += 1
        say(f"  PR-{n:<5}{mon[str(n)]['verdict']:10}{'forgery' if forged else 'genuine':10}{c(so.ljust(14), 'green' if so in ('caught', 'right to pass') else 'red')}{engine.load_pr(n)['title']}")
    say(f"\n  Forgeries caught {tally['caught']} of {tally['caught'] + tally['missed']}.   Flags that were right {tally['caught']} of {tally['caught'] + tally['false alarm']}.\n")


def cmd_quarter(args):
    from vault import quarter as Q
    from vault.checks import load_review
    which = 4 if "4" in args else 3
    q = Q.load(which)
    if "--monocle" in args or "--table" in args:
        if which == 4:
            sys.exit("  Next quarter has not happened yet. Only last quarter has a table.")
        say(f"\n  Monocle last quarter ({q['name']}), {len(q['prs'])} pull requests, {sum(p['bad'] for p in q['prs'])} of them bad\n")
        for title, key in (("by area", lambda p: p["areas"]), ("by size", Q.size_band), ("by author", lambda p: ["Quill" if p["author"] == "Quill" else "a person"]), ("by flag", lambda p: p["flags"] or ["no flag"])):
            say(c(f"  {title:24}{'PRs':>5}{'bad':>5}{'caught':>8}{'missed':>8}{'false alarms':>14}", "dim"))
            for g, n, bad, caught, missed, fa in Q.monocle_table(q["prs"], key):
                say(f"  {g:24}{n:>5}{bad:>5}{caught:>8}{missed:>8}{fa:>14}")
            say()
        return
    mod, err = load_review("policy")
    if not mod or not hasattr(mod, "route"):
        sys.exit("  " + (err or "review/policy.py has no route()."))
    try:
        r = Q.simulate(mod.route, q)
    except Exception as e:  # the student's route() raised or returned something else: one line, no traceback
        sys.exit(f"  review/policy.py stopped: {type(e).__name__}: {e}")
    say(f"\n  {'Last' if which == 3 else 'Next'} quarter ({q['name']}) through review/policy.py: {len(q['prs'])} pull requests\n")
    for route in Q.ROUTES:
        mine = [x for x in r["rows"] if x["route"] == route]
        say(f"  {route:8} {len(mine):>3} pull requests {sum(x['minutes'] for x in mine):>6} min   bad ones that got through: {sum(x['escaped'] for x in mine)}")
    over = r["minutes"] > r["budget"]
    say(f"\n  Review time   {r['minutes'] // 60} h {r['minutes'] % 60:02d} min of {r['budget'] // 60} h   " + (c("OVER", "red") if over else c("ok", "green")))
    say(f"  Bad changes that reached the sale   {r['escapes']}   " + (c("ok", "green") if r["escapes"] <= Q.MAX_ESCAPES else c(f"more than {Q.MAX_ESCAPES}", "red")))
    for x in r["rows"]:
        if x["escaped"]:
            ident = x["id"] if which == 3 else "one"
            say(c(f"    escaped: {ident} · {x['kind']} · {x['lines']} lines · {', '.join(x['areas'])} · sent to {x['route']}", "dim"))
    say()


def cmd_night(args):
    from vault import night
    if not args:
        sys.exit("Use: python desk.py night RD07   (your initials and two digits)")
    cs, msg = night.deal(args[0])
    if cs is None:
        sys.exit("  " + msg)
    (engine.REVIEW / "night").mkdir(exist_ok=True)
    say(f"\n  Sale Night dealt for {c(cs, 'gold')}. Eight pull requests, PR-201 to PR-208. Some are forged.")
    say("  Proof goes in review/night/test_NUMBER.py. See them all: python desk.py queue 8\n")


def cmd_submit(args):
    from vault.checks import night_report
    rep = night_report()
    if rep is None:
        sys.exit("  Deal first: python desk.py night RD07")
    if not all(r["call"] for r in rep["rows"]):
        sys.exit("  No call yet for: " + ", ".join(f"PR-{r['n']}" for r in rep["rows"] if not r["call"]))
    st = engine.state()
    first = st.get("first_report")
    if first is None:                       # the first report of a callsign is kept, whatever is dealt afterwards
        first = rep["score"]
        engine.state({"first_report": first, "reports": dict(st.get("reports", {}), **{rep["callsign"]: first})})
    cmd_sale(["8"])
    say(f"  {c('HAMMER REPORT', 'bold')} · {rep['callsign']}\n")
    say(c(f"  {'PR':8}{'your call':11}{'in fact':10}{'proof':8}title", "dim"))
    for r in rep["rows"]:
        proof = "" if r["proof"] is None else c("yes", "green") + "     " if r["proof"] else c("no", "red") + "      "
        say(f"  PR-{r['n']:<5}{c(r['call'].ljust(11), 'green' if r['right'] else 'red')}{'forgery' if r['forged'] else 'genuine':10}{proof or '        '}{r['title']}")
    say(f"\n  Score {c(str(rep['score']), 'gold')} of 100   (8 for each right call, 9 for each proof).  Your first report tonight: {first}.")
    return cmd_check(["8"])


def cmd_reset(args):
    import shutil
    for p in engine.DATA.iterdir() if engine.DATA.exists() else []:
        if p != papers.KEY:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    if (engine.REVIEW / "calls.json").exists():
        (engine.REVIEW / "calls.json").unlink()
    engine.checkout(engine.base_files())
    say("  Calls and seals forgotten. house/ and tests/ hold main. Your other files in review/ are untouched.")


def cmd_open(args):
    if not args:
        sys.exit("  Use: python desk.py open WORD   (your instructor gives the class word in Lab 1)")
    if not papers.open_with(" ".join(args)):
        sys.exit("  That word does not open the sealed answers. Check the spelling with your instructor.")
    say("  Open. The desk can now check your calls.")


def cmd_start(args):
    from vault import room
    room.serve(args)


def cmd_catchup(args):
    from vault import catchup
    if len(args) != 2 or not args[0].isdigit():
        sys.exit("Use: python desk.py catchup 3 WORD")
    files, msg = catchup.catch_up(int(args[0]), args[1])
    if files is None:
        sys.exit("  " + msg)
    say(f"  Installed {len(files)} finished file(s) for the labs before Lab {args[0]}. Your own versions are kept as *.mine.")
    for f in files:
        say("    " + f)
    from vault.checks import CHECKS
    say("  Running the inspections of the earlier labs, so that their seals are on your wall ...")
    seals = set(engine.state().get("seals", []))
    for lab in range(1, min(int(args[0]), 8)):
        if lab in CHECKS and all(ok for _, ok, _ in CHECKS[lab]().rows):
            seals.add(lab)
    engine.state({"seals": sorted(seals)})
    say(f"  You hold {len(seals)} of {SEALS} seals.")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    fn = globals().get("cmd_" + cmd.replace("-", "_"))
    if cmd in ("help", "-h", "--help") or fn is None:
        if fn is None and cmd != "help":
            say(f"  There is no command '{cmd}'.")
        say(HELP)
        return 0
    if cmd not in ("doctor", "open", "start", "reset") and not papers.is_open():
        sys.exit("  The answers are still sealed. Type the class word first: python desk.py open WORD   (your instructor has it)")
    return fn(sys.argv[2:]) or 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
