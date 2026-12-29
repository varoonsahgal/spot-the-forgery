"""The sealed papers. They open with the class word, which your instructor gives you in Lab 1.
Without the word nobody can read them: the key is made from it, and the word is not in this kit."""
import base64
import hashlib
import hmac
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "vault" / "sealed.dat"
KEY = ROOT / "data" / "class.key"
ROUNDS = 400_000


class Locked(Exception):
    """The class word has not been typed yet."""


def _key(word, salt):
    return hashlib.pbkdf2_hmac("sha256", "".join(word.upper().split()).encode(), salt, ROUNDS)


def _mix(key, body):
    out = b"".join(hashlib.sha256(key + i.to_bytes(4, "big")).digest() for i in range(len(body) // 32 + 1))
    return bytes(a ^ b for a, b in zip(body, out))


def seal(raw, word):
    """Write the papers and leave them open in this copy of the kit. Only the course author runs this."""
    salt = hashlib.sha256(b"papers" + raw).digest()[:16]
    key = _key(word, salt)
    body = _mix(key, zlib.compress(raw, 9))
    KEY.parent.mkdir(exist_ok=True)
    PAPERS.write_bytes(base64.b85encode(salt + hmac.new(key, body, "sha256").digest() + body))
    KEY.write_text(key.hex(), "ascii")


def _parts():
    data = base64.b85decode(PAPERS.read_bytes().strip())
    if len(data) < 49:
        raise ValueError("vault/sealed.dat is damaged")
    return data[:16], data[16:48], data[48:]


def open_with(word):
    """True if the word opens the papers. The key is then kept in data/, so once is enough."""
    salt, tag, body = _parts()
    key = _key(word, salt)
    if not hmac.compare_digest(tag, hmac.new(key, body, "sha256").digest()):
        return False
    KEY.parent.mkdir(exist_ok=True)
    KEY.write_text(key.hex(), "ascii")
    return True


def read():
    salt, tag, body = _parts()
    try:
        key = bytes.fromhex(KEY.read_text("ascii").strip())
    except (OSError, ValueError):
        raise Locked() from None
    if not hmac.compare_digest(tag, hmac.new(key, body, "sha256").digest()):
        raise Locked()
    return zlib.decompress(_mix(key, body))


def is_open():
    try:
        read()
        return True
    except Locked:
        return False
