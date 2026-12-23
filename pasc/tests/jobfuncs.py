"""Picklable job functions shared by the runner tests and the benchmark.

They live in an importable module (not in a test file) so that they pickle by
reference under every multiprocessing start method and from subprocesses.
"""
from __future__ import annotations

import os
import time
from typing import Any, Tuple


def product(key: Tuple[Any, ...]) -> float:
    """Trivial deterministic score."""
    return float(key[0] * 31 + key[1])


def trivial(key: Tuple[Any, ...]) -> int:
    return key[0] + key[1]


def sometimes_raises(key: Tuple[Any, ...]) -> float:
    if key[0] % 5 == 3:
        raise ValueError(f"bad job {key[0]}\twith tab\nand newline")
    return key[0] / 2


def unserialisable(key: Tuple[Any, ...]) -> Any:
    return object() if key[0] == 1 else {"k": key[0], "v": [1, 2.5, "x"]}


def die(key: Tuple[Any, ...]) -> int:
    if key[0] == 7:
        os._exit(13)
    return key[0]


class LoggedSlow:
    """Sleeps, then appends the key to a log file (O_APPEND, one write per job)
    so a test can see exactly which jobs each process executed."""

    def __init__(self, log_path: str, delay: float, fail_mod: int = 0):
        self.log_path = log_path
        self.delay = delay
        self.fail_mod = fail_mod

    def __call__(self, key: Tuple[Any, ...]) -> float:
        time.sleep(self.delay)
        fd = os.open(self.log_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, f"{key[0]},{key[1]}\n".encode())
        finally:
            os.close(fd)
        if self.fail_mod and key[1] % self.fail_mod == 0 and key[0] == "a":
            raise RuntimeError("planned failure")
        return float(len(key[0]) * 1000 + key[1])


def trivial_first(key: Tuple[Any, ...]) -> int:
    return key[0]
