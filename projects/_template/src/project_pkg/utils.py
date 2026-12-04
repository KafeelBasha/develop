"""Utility helpers for template project."""
from __future__ import annotations
import os,sys                        # ruff violation: E401 multiple imports on one line
x=1+1                                # ruff violation: E225 missing whitespace around operator

def greet(name:str)->str:            # ruff violation: E231 missing whitespace after ':'
    return f"Hello, {name}"
