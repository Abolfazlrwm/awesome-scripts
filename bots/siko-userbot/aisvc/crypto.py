"""API keys encrypted at rest with stdlib only (no extra dependency).

Construction: encrypt-then-MAC. Keystream = HMAC-SHA256(enc_key, nonce || counter) (CTR with an HMAC PRF),
tag = HMAC-SHA256(mac_key, nonce || ciphertext). Master key = SHA-256 of a secret
(env AI_SECRET, falling back to BOT_TOKEN). Values are stored as "enc1:<base64>".
Legacy plaintext values (no prefix) are still readable and get re-encrypted when re-saved.
"""
import base64
import hashlib
import hmac
import os
PREFIX = "enc1:"
_keys = None

def configure(secret: str) -> None:
    global _keys
    master = hashlib.sha256(("sikoself-ai|" + (secret or "")).encode()).digest()
    _keys = (hmac.new(master, b"enc", hashlib.sha256).digest(), hmac.new(master, b"mac", hashlib.sha256).digest())

def _k():
    if _keys is None:
        configure(os.getenv("AI_SECRET") or os.getenv("BOT_TOKEN") or "")
    return _keys

def _stream(enc: bytes, nonce: bytes, n: int) -> bytes:
    out, i = bytearray(), 0
    while len(out) < n:
        out += hmac.new(enc, nonce + i.to_bytes(8, "big"), hashlib.sha256).digest()
        i += 1
    return bytes(out[:n])

def encrypt(plain: str) -> str:
    enc, mac = _k()
    data = plain.encode()
    nonce = os.urandom(16)
    ct = bytes(a ^ b for a, b in zip(data, _stream(enc, nonce, len(data))))
    tag = hmac.new(mac, nonce + ct, hashlib.sha256).digest()
    return PREFIX + base64.urlsafe_b64encode(nonce + ct + tag).decode()

def is_encrypted(v: str) -> bool:
    return (v or "").startswith(PREFIX)

def decrypt(stored: str) -> str:
    """Raises ValueError if the value was tampered with or the secret changed."""
    if not is_encrypted(stored):
        return stored or ""
    enc, mac = _k()
    try:
        raw = base64.urlsafe_b64decode(stored[len(PREFIX):].encode())
    except Exception as e:
        raise ValueError("bad ciphertext") from e
    if len(raw) < 48:
        raise ValueError("bad ciphertext")
    nonce, ct, tag = raw[:16], raw[16:-32], raw[-32:]
    if not hmac.compare_digest(tag, hmac.new(mac, nonce + ct, hashlib.sha256).digest()):
        raise ValueError("key cannot be decrypted (wrong AI_SECRET/BOT_TOKEN?)")
    return bytes(a ^ b for a, b in zip(ct, _stream(enc, nonce, len(ct)))).decode()
