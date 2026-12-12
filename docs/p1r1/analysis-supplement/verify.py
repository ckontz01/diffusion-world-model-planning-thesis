"""Run the analysis from any directory and compare against the archived results."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

here = Path(__file__).resolve().parent
archived = json.loads((here / "results.json").read_text(encoding="utf-8"))
computed = json.loads(subprocess.check_output([sys.executable, str(here / "reproduce.py")]))


def verify(expected, actual, label="root"):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(expected) != set(actual):
            raise ValueError(f"Different keys at {label}")
        return sum(verify(expected[k], actual[k], label + "/" + k) for k in expected)
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8, err_msg=label)
    return np.size(expected)


print(f"Verified {verify(archived, computed)} numerical values in results.json.")
