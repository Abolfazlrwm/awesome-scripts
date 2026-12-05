"""Time sources; always call through the module so tests can patch them."""
import time

def mono() -> float:
    return time.monotonic()

def wall() -> float:
    return time.time()
