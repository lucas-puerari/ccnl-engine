"""Every web address in the knowledge files names a whole host.

An address cut after its first letter ("https://w") reads as a source and
leads nowhere.
"""

from __future__ import annotations

import re
from importlib.resources import files

_HOST = re.compile(r"https?://([^\s\"\\/,;)>]*)")


def test_no_address_is_cut() -> None:
    """The host of each address has a dot, in values and in notes."""
    folder = files("italian_payroll_engine.knowledge") / "agreement"
    cut = [
        (file.name, host)
        for file in folder.iterdir()
        if file.name.endswith(".json")
        for host in _HOST.findall(file.read_text(encoding="utf-8"))
        if "." not in host
    ]
    assert cut == []
