"""hush_street_lit: hush_street with every window glowing (the laughing town at midnight)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("setlib_hush_street_base",
                                               os.path.join(os.path.dirname(os.path.abspath(__file__)), "hush_street.py"))
_hs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hs)


def build(rng, lk):
    _hs.build(rng, lk, lit=True)
