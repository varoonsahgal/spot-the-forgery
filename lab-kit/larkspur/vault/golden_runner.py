"""Runs a reviewer's golden.py against whatever `house` package is in the current folder."""
import importlib.util
import json
import os
import random
import sys

sys.path.insert(0, os.getcwd())
result, sys.stdout = sys.stdout, sys.stderr   # a print() in golden.py goes to the side, never into the result
spec = importlib.util.spec_from_file_location("golden", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
cases = list(mod.cases(random.Random(2026)))[:4000]
out, errors = [], []
for case in cases:
    try:
        out.append(repr(mod.probe(case)))
    except Exception as e:
        out.append("raised " + type(e).__name__)
        errors.append(f"{type(e).__name__}: {e}")
result.write(json.dumps({"cases": [repr(c) for c in cases], "out": out, "raised": len(errors), "error": errors[0] if errors else ""}))
