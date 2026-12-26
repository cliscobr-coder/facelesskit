"""football_field_crowd: football_field with the stands packed (giant_crush, 10 Dec 2026)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("setlib_football_field", os.path.join(os.path.dirname(__file__), "football_field.py"))
_ff = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ff)


def build(rng, lk):
    _ff.build(rng, lk, crowd=True)
