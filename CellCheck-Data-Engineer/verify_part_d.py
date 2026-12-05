"""Execute the original instructor Part D checks against the standalone package."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
# ===================== SETUP: imports + mini test framework =====================
import math
import random
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np
import pandas as pd


pd.set_option("display.width", 120)
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

_SCORES = {}   # part -> (earned, possible)


def run_tests(part, tests):
    """Run a list of (name, test_function, points) tuples and record the score for `part`."""
    earned = possible = 0
    print(f"========== Part {part} tests ==========")
    for name, fn, pts in tests:
        possible += pts
        try:
            fn()
        except NotImplementedError:
            print(f"⬜ TODO   {name}  (not implemented yet)")
        except AssertionError as e:
            print(f"❌ FAIL   {name}  -> {e}")
        except Exception as e:  # noqa: BLE001 - we want to report every error
            print(f"💥 ERROR  {name}  -> {type(e).__name__}: {e}")
        else:
            earned += pts
            print(f"✅ PASS   {name}  (+{pts})")
    _SCORES[part] = (earned, possible)
    print(f"---------- Part {part}: {earned}/{possible} points ----------")


def assert_close(actual, expected, tol=1e-6, msg=""):
    """Assert two numbers (or arrays) are equal within a tolerance."""
    assert np.allclose(actual, expected, atol=tol, rtol=1e-6), f"{msg} expected {expected}, got {actual}"


def assert_raises(exc_type, fn, *args, **kwargs):
    """Assert that calling fn(*args, **kwargs) raises exc_type."""
    try:
        fn(*args, **kwargs)
    except NotImplementedError:
        raise
    except exc_type:
        return
    except Exception as e:  # noqa: BLE001
        raise AssertionError(f"expected {exc_type.__name__}, got {type(e).__name__}") from e
    raise AssertionError(f"expected {exc_type.__name__} to be raised")


def try_demo(fn):
    """Run a demo function; print a friendly message if a part is not finished yet."""
    try:
        return fn()
    except NotImplementedError:
        print("⬜ Demo skipped — finish the functions/classes this demo uses first.")



from cellcheck.data_pipeline import *
from generate_data import generate_dataset
CYCLE_CSV, CELLS_CSV, TRUTH_CSV = generate_dataset()
CELLS_DF = pd.read_csv(CELLS_CSV)
_SMALL_CYC = pd.DataFrame({
    "cell_id": ["X"] * 12 + ["Y"] * 3,
    "cycle": list(range(11, -1, -1)) + [0, 1, 2],
    "capacity_ah": [5.0, 5.0, 5.0, 0.0, 5.0, 5.0, 6.0, 5.0, np.nan, 5.0, 5.0, 5.0, 3.0, 2.9, 2.8],
    "internal_resistance_mohm": ["20"] * 11 + ["n/a"] + ["18", "18.5", "19"],
    "avg_temp_c": [25.0] * 15,
})

def _test_d1():
    raw = load_cycle_data(CYCLE_CSV)
    assert len(raw) == 5134 and "capacity_ah" in raw.columns

def _test_d2():
    before = _SMALL_CYC.copy()
    c = clean_cycle_data(_SMALL_CYC)
    pd.testing.assert_frame_equal(_SMALL_CYC, before)
    x = c[c["cell_id"] == "X"]
    assert x["cycle"].tolist() == list(range(12))
    assert_close(x["capacity_ah"].to_numpy(), np.full(12, 5.0), msg="0, NaN and the 6.0 spike must be repaired:")
    assert_close(c[c["cell_id"] == "Y"]["capacity_ah"].tolist(), [3.0, 2.9, 2.8])
    assert_close(x["internal_resistance_mohm"].iloc[0], 20.0)

def _test_d3():
    c = clean_cycle_data(load_cycle_data(CYCLE_CSV))
    assert len(c) == 5109
    assert c[["capacity_ah", "internal_resistance_mohm"]].isna().sum().sum() == 0
    assert (c["capacity_ah"] > 0).all()
    jumps = c.groupby("cell_id")["capacity_ah"].diff().abs()
    assert jumps.max() < 0.1, "spikes should be removed"

def _test_d4():
    st = latest_status(clean_cycle_data(load_cycle_data(CYCLE_CSV)), CELLS_DF).set_index("cell_id")
    assert len(st) == 9 and st.loc["C06", "cycle"] == 300 and st.loc["C01", "cycle"] == 600
    assert st.loc["C03", "status"] == "End-of-Life"
    assert set(st.loc[["C04", "C05", "C06"], "status"]) == {"Healthy"}
    assert_close(st.loc["C01", "soh_pct"], 100 * st.loc["C01", "capacity_ah"] / 5.0)

def _test_d5():
    st = latest_status(clean_cycle_data(load_cycle_data(CYCLE_CSV)), CELLS_DF)
    s = chemistry_summary(st)
    assert list(s.columns) == ["n_cells", "mean_soh", "min_soh", "mean_resistance_mohm"]
    assert (s["n_cells"] == 3).all()
    assert s["mean_soh"].idxmax() == "LFP" and s["min_soh"].idxmin() == "NMC"

def _test_d6():
    g = resistance_growth(clean_cycle_data(load_cycle_data(CYCLE_CSV)))
    assert len(g) == 9 and (g > 0).all()
    assert g["C06"] < g["C01"], "a younger cell has less resistance growth"
    small = resistance_growth(clean_cycle_data(_SMALL_CYC))
    assert_close(small["Y"], 100 * (19 - 18) / 18)

def _test_d7():
    p = soh_pivot(clean_cycle_data(load_cycle_data(CYCLE_CSV)), CELLS_DF)
    assert list(p.index) == [0, 100, 200, 300, 400, 500, 600] and p.shape[1] == 9
    assert np.isnan(p.loc[600, "C06"]) and p.loc[0].min() > 98

run_tests("D", [
    ("load_cycle_data", _test_d1, 1),
    ("clean_cycle_data on a small hand-made DataFrame", _test_d2, 1),
    ("clean_cycle_data on the full dataset", _test_d3, 1),
    ("latest_status", _test_d4, 1),
    ("chemistry_summary", _test_d5, 1),
    ("resistance_growth", _test_d6, 1),
    ("soh_pivot", _test_d7, 1),
])
if _SCORES["D"] != (7,7):
    raise SystemExit("Part D did not pass all checks")
