"""The Viewing Room: the queue, the diffs, your calls and the books on one page. Listens on this laptop only."""
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import engine
from .labs import LABS, SEALS

PORT = 8470
LOCK = threading.Lock()


def queue_rows(lab):
    calls = engine.calls()
    rows = []
    if lab == 8 and not engine.state().get("night"):
        return rows
    for n in LABS[lab][1]:
        pr = engine.load_pr(n)
        ch = engine.Change(pr)
        rows.append({"n": n, "title": pr["title"], "lines": ch.size(), "files": len(ch.files), "call": calls.get(n), "author": pr["author"]})
    return rows


def state(lab=None):
    st = engine.state()
    lab = lab or st.get("lab") or 1
    night = st.get("night") or {}
    return {"lab": lab, "labs": [{"n": n, "title": t, "has_queue": bool(q)} for n, (t, q) in LABS.items()],
            "seals": st.get("seals", []), "total": SEALS, "queue": queue_rows(lab), "sale": st.get(f"sale{lab}"),
            "callsign": night.get("callsign"), "checkout": st.get("checkout", "main")}


def one(n):
    pr = engine.load_pr(n)
    ch = engine.Change(pr)
    return {"n": n, "title": pr["title"], "author": pr["author"], "ticket": pr["ticket"], "description": pr["description"],
            "commits": [c["title"] for c in pr.get("commits", [])], "diff": ch.unified(), "lines": ch.size(), "files": ch.files,
            "call": engine.calls().get(n)}


def hold(lab):
    from . import sale
    queue, calls = LABS[lab][1], engine.calls()
    missing = [n for n in queue if n not in calls]
    if lab == 8 and engine.state().get("first_report") is None:
        return {"error": "Sale Night has one sale, and the hammer report holds it: python desk.py submit"}
    if missing:
        return {"error": "The sale can't open: no call yet for " + ", ".join(f"PR-{n}" for n in missing) + "."}
    b = sale.books(queue, calls)
    lots = [{"id": k, "title": r["title"], "status": r["status"], "winner": r["winner"] or "",
             "hammer": engine.money(r["hammer"]) if r["hammer"] is not None else "", "total": engine.money(r["total"]) if r["total"] is not None else ""}
            for k, r in b["asis"]["lots"].items()]
    summary = {"hung": b["hung"], "wrong": b["wrong"], "false_alarms": b["false_alarms"], "lines": b["lines"], "forged": b["forged"], "genuine": b["genuine"]}
    engine.state({"lab": lab, f"sale{lab}": summary})
    return dict(summary, lots=lots, merged=b["merged"], wrong_text=engine.money(b["wrong"]), rework=engine.money(b["rework"]))


def inspect(lab):
    from .checks import CHECKS
    if lab == 8 and engine.state().get("night") and engine.state().get("first_report") is None:
        return {"error": "The inspection for Sale Night comes with your hammer report: python desk.py submit"}
    sheet = CHECKS[lab]()
    rows = [{"name": name, "ok": ok, "look": look} for name, ok, look in sheet.rows]
    done = all(r["ok"] for r in rows)
    seals = set(engine.state().get("seals", []))
    seals.add(lab) if done else seals.discard(lab)
    engine.state({"seals": sorted(seals), "lab": lab})
    return {"rows": rows, "done": done, "seals": sorted(seals)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, kind="application/json", code=200):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/":
                return self.send((engine.ROOT / "vault" / "room.html").read_bytes(), "text/html")
            if u.path == "/api/state":
                return self.send(state(int(q["lab"]) if q.get("lab") else None))
            if u.path == "/api/pr":
                return self.send(one(int(q["n"])))
            self.send({"error": "not found"}, code=404)
        except Exception as e:
            self.send({"error": f"{type(e).__name__}: {e}"}, code=500)

    def do_POST(self):
        u = urlparse(self.path)
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"):
            return self.send({"error": "this page only answers this laptop"}, code=403)
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        try:
            with LOCK:
                if u.path == "/api/call":
                    n, call = int(body["n"]), body["call"]
                    calls = engine.calls()
                    if call in ("genuine", "forgery"):
                        calls[n] = call
                    else:
                        calls.pop(n, None)
                    engine.save_calls(calls)
                    return self.send({"ok": True})
                if u.path == "/api/lab":
                    engine.state({"lab": int(body["lab"])})
                    return self.send({"ok": True})
                if u.path == "/api/sale":
                    return self.send(hold(int(body["lab"])))
                if u.path == "/api/check":
                    return self.send(inspect(int(body["lab"])))
            self.send({"error": "not found"}, code=404)
        except Exception as e:
            self.send({"error": f"{type(e).__name__}: {e}"}, code=500)


def serve(args):
    port = PORT
    for a in args:
        if a.isdigit():
            port = int(a)
    server = None
    for p in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit("  No free port between %d and %d. Close other copies of the Viewing Room." % (port, port + 19))
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"\n  The Viewing Room is open at {url}\n  Leave this window running. Open a second terminal for your commands. Stop with Ctrl+C.\n", flush=True)
    if "--no-browser" not in args:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  The Viewing Room is closed.")
