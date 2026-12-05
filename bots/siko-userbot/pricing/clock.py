"""Time source. Always call through the module (clock.time_ms()) so tests can patch it."""
import time

def time_ms():
    return int(time.time() * 1000)

def time_s():
    return time.time()

def perf():
    return time.perf_counter()
