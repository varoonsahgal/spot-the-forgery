"""Sale Night: eight pull requests, dealt by callsign. Some are forged. Which ones depends on the callsign."""
import hashlib
import json
import re

from . import engine

SLOTS = list(range(201, 209))


def forged_for(callsign):
    order = sorted(SLOTS, key=lambda n: hashlib.sha256(f"larkspur:{callsign}:{n}".encode()).hexdigest())
    return sorted(order[:4])


def deal(callsign):
    cs = callsign.strip().upper()
    if not re.fullmatch(r"[A-Z]{2,3}\d{2}", cs):
        return None, "A callsign is your initials and two digits, for example RD07."
    forged = forged_for(cs)
    slots = engine.sealed()["night"]
    for n in SLOTS:
        pr = slots[str(n)]["forged" if n in forged else "genuine"]
        (engine.QUEUE / f"PR-{n}.json").write_text(json.dumps(pr, indent=1) + "\n", "utf-8")
    st = engine.state()
    if st.get("night", {}).get("callsign") != cs:      # a new night: the calls for the eight slots start empty
        engine.save_calls({k: v for k, v in engine.calls().items() if k not in SLOTS})
    engine.state({"night": {"callsign": cs}, "first_report": st.get("reports", {}).get(cs), "sale8": None})
    return cs, "ok"
