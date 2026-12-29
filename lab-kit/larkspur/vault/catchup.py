"""Catch-up packs: finished files for earlier labs, locked with a code word from your instructor."""
import base64
import hashlib
import hmac
import json
import zlib

from .engine import ROOT

PACKS = ROOT / "vault" / "packs"


def stream(word, salt, n):
    key = hashlib.pbkdf2_hmac("sha256", "".join(word.upper().split()).encode(), salt, 200_000)
    out, i = b"", 0
    while len(out) < n:
        out += hashlib.sha256(key + i.to_bytes(4, "big")).digest()
        i += 1
    return key, out[:n]


def lock(files, word, salt):
    raw = zlib.compress(json.dumps(files).encode())
    key, ks = stream(word, salt, len(raw))
    body = bytes(a ^ b for a, b in zip(raw, ks))
    return base64.b64encode(salt + hmac.new(key, body, "sha256").digest() + body).decode()


def unlock(blob, word):
    data = base64.b64decode(blob)
    salt, tag, body = data[:16], data[16:48], data[48:]
    key, ks = stream(word, salt, len(body))
    if not hmac.compare_digest(tag, hmac.new(key, body, "sha256").digest()):
        return None
    return json.loads(zlib.decompress(bytes(a ^ b for a, b in zip(body, ks))))


def catch_up(lab, word):
    """Install the finished files for every lab before `lab`. Your versions are kept as *.mine. Calls are merged."""
    pack = PACKS / f"before-lab-{lab:02d}.txt"
    if not pack.exists():
        return None, f"There is no catch-up pack for Lab {lab}."
    files = unlock(pack.read_text("utf-8"), word)
    if files is None:
        return None, "That code word does not open this pack. Ask your instructor."
    for rel, text in files.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if rel == "review/calls.json":
            mine = json.loads(target.read_text("utf-8")) if target.exists() else {}
            mine.update(json.loads(text))
            text = json.dumps({k: mine[k] for k in sorted(mine)}, indent=1) + "\n"
        elif target.exists() and target.read_text("utf-8") != text:
            target.with_suffix(target.suffix + ".mine").write_text(target.read_text("utf-8"), "utf-8")
        target.write_text(text, "utf-8")
    return list(files), "ok"
