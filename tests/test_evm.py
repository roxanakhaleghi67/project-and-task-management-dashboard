"""Unit tests for the pure earned-value logic in :mod:`evm`.

Runs under pytest in CI:

    python -m pytest -q

The module can also be executed directly, without pytest installed, as a
lightweight smoke runner:

    python tests/test_evm.py
"""

from __future__ import annotations

import ast
import io
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import evm  # noqa: E402  (path set up above)

EXAMPLES = ROOT / "examples"
PROJECT_SAMPLE = EXAMPLES / "project_sample.csv"
DAILY_SAMPLE = EXAMPLES / "daily_progress_sample.csv"


def _sample_df() -> pd.DataFrame:
    return pd.read_csv(PROJECT_SAMPLE, encoding="utf-8-sig")


# --------------------------------------------------------------------------- #
# Validation
# --------------------------------------------------------------------------- #
def test_missing_columns_detects_absence():
    df = pd.DataFrame({"Activity": ["a"], "PV": [1]})
    missing = evm.missing_columns(df)
    assert "EV" in missing and "AC" in missing
    assert "Activity" not in missing


def test_prepare_project_data_strips_and_coerces():
    df = pd.DataFrame(
        {
            " Activity ": ["a"],
            "PV ": ["100"],
            "EV": ["80"],
            "AC": ["90"],
            "Planned %": ["50"],
            "Actual %": ["40"],
        }
    )
    out = evm.prepare_project_data(df)
    assert list(out.columns) == evm.REQUIRED_COLUMNS
    assert pd.api.types.is_numeric_dtype(out["PV"])
    assert out["PV"].iloc[0] == 100.0


def test_prepare_project_data_raises_on_missing_column():
    df = pd.DataFrame({"Activity": ["a"], "PV": [1], "EV": [1]})
    try:
        evm.prepare_project_data(df)
    except ValueError as exc:
        assert "AC" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("expected ValueError")


def test_prepare_project_data_raises_when_no_usable_rows():
    df = pd.DataFrame(
        {
            "Activity": ["a"],
            "PV": ["n/a"],
            "EV": ["n/a"],
            "AC": ["n/a"],
            "Planned %": [1],
            "Actual %": [1],
        }
    )
    try:
        evm.prepare_project_data(df)
    except ValueError:
        pass
    else:  # pragma: no cover - defensive
        raise AssertionError("expected ValueError")


# --------------------------------------------------------------------------- #
# Indicators
# --------------------------------------------------------------------------- #
def test_project_indicators_match_sample_arithmetic():
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)

    assert ind["total_PV"] == 100_000
    assert ind["total_EV"] == 85_000
    assert ind["total_AC"] == 94_000
    assert ind["SPI"] == 0.85
    assert math.isclose(ind["CPI"], 85_000 / 94_000, rel_tol=1e-9)
    assert ind["SV"] == -15_000
    assert ind["CV"] == -9_000
    assert math.isclose(ind["progress"], 85.0, rel_tol=1e-9)
    assert ind["BAC"] == 100_000


def test_project_indicators_forecasts_are_consistent():
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)

    # EAC = AC + (BAC - EV) / CPI ; ETC = EAC - AC ; VAC = BAC - EAC
    assert math.isclose(ind["EAC"], ind["total_AC"] + (ind["BAC"] - ind["total_EV"]) / ind["CPI"], rel_tol=1e-9)
    assert math.isclose(ind["ETC"], ind["EAC"] - ind["total_AC"], rel_tol=1e-9)
    assert math.isclose(ind["VAC"], ind["BAC"] - ind["EAC"], rel_tol=1e-9)
    assert math.isnan(ind["EAC"]) is False


def test_project_indicators_handle_zero_totals():
    df = pd.DataFrame(
        {
            "Activity": ["a", "b"],
            "PV": [0, 0],
            "EV": [0, 0],
            "AC": [0, 0],
            "Planned %": [0, 0],
            "Actual %": [0, 0],
        }
    )
    ind = evm.project_indicators(df)
    assert ind["SPI"] == 0.0
    assert ind["CPI"] == 0.0
    assert ind["progress"] == 0.0
    assert math.isnan(ind["EAC"])
    assert math.isnan(ind["ETC"])
    assert math.isnan(ind["VAC"])


def test_add_task_indicators_zero_safe():
    df = pd.DataFrame(
        {
            "Activity": ["a", "b"],
            "PV": [100, 0],
            "EV": [50, 10],
            "AC": [0, 20],
            "Planned %": [10, 0],
            "Actual %": [5, 0],
        }
    )
    out = evm.add_task_indicators(df)
    assert out["SPI"].tolist() == [0.5, 0.0]
    assert out["CPI"].tolist() == [0.0, 0.5]


# --------------------------------------------------------------------------- #
# S-curve
# --------------------------------------------------------------------------- #
def test_build_synthetic_daily_is_cumulative():
    df = evm.prepare_project_data(_sample_df())
    daily = evm.build_synthetic_daily(df)
    assert len(daily) == len(df)
    assert daily["Planned_EV"].tolist()[-1] == 100_000
    assert daily["Actual_EV"].tolist()[-1] == 85_000
    assert daily["Planned_EV"].is_monotonic_increasing


def test_parse_daily_data_normalises():
    daily = pd.read_csv(DAILY_SAMPLE)
    out = evm.parse_daily_data(daily)
    assert pd.api.types.is_datetime64_any_dtype(out["Date"])
    assert pd.api.types.is_numeric_dtype(out["Planned_EV"])


def test_parse_daily_data_rejects_missing_columns():
    try:
        evm.parse_daily_data(pd.DataFrame({"Date": ["2025-01-01"]}))
    except ValueError as exc:
        assert "Planned_EV" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("expected ValueError")


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #
def test_summary_dataframe_lists_all_metrics():
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)
    summary = evm.summary_dataframe(ind)
    assert summary["Metric"].tolist() == ["Progress %", "SPI", "CPI", "SV", "CV", "EAC", "ETC", "VAC"]
    assert len(summary) == 8


def test_managerial_advice_is_non_empty_and_reacts_to_bad_numbers():
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)
    advices = evm.managerial_advice(ind)
    assert len(advices) >= 5
    joined = " ".join(advices)
    assert "عقب" in joined  # SPI < 1
    assert "بیش‌بود هزینه" in joined  # CPI < 1


def test_managerial_advice_good_project():
    indicators = {
        "SPI": 1.1, "CPI": 1.2, "SV": 5.0, "CV": 5.0,
        "EAC": 90.0, "BAC": 100.0, "VAC": 10.0, "ETC": 20.0,
    }
    advices = evm.managerial_advice(indicators)
    joined = " ".join(advices)
    assert "جلوتر از برنامه" in joined
    assert "صرفه‌جویی" in joined


def test_excel_report_roundtrip():
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)
    summary = evm.summary_dataframe(ind)
    data = evm.build_excel_report(summary, evm.add_task_indicators(df))
    assert isinstance(data, (bytes, bytearray))
    assert len(data) > 0
    sheets = pd.read_excel(io.BytesIO(data), sheet_name=None)
    assert set(sheets) == {"Summary", "Tasks"}
    assert len(sheets["Tasks"]) == 4


def test_pdf_report_optional():
    try:
        import reportlab  # noqa: F401
    except ImportError:
        return  # optional dependency not installed locally; CI installs it
    df = evm.prepare_project_data(_sample_df())
    ind = evm.project_indicators(df)
    data = evm.build_pdf_report(evm.summary_dataframe(ind))
    assert data[:4] == b"%PDF"


# --------------------------------------------------------------------------- #
# UI wiring (source-level, no Streamlit server needed)
# --------------------------------------------------------------------------- #
def test_pm3_wires_evm_functions():
    """The Streamlit app must call the extracted pure functions."""
    source = (ROOT / "PM3.py").read_text(encoding="utf-8")
    tree = ast.parse(source)  # also asserts the file is syntactically valid
    called = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "evm"
    }
    expected = {
        "prepare_project_data",
        "project_indicators",
        "add_task_indicators",
        "managerial_advice",
        "summary_dataframe",
        "build_excel_report",
        "build_pdf_report",
        "build_synthetic_daily",
        "parse_daily_data",
    }
    missing = expected - called
    assert not missing, f"PM3.py does not call evm.{sorted(missing)}"


# --------------------------------------------------------------------------- #
# Standalone runner (no pytest required)
# --------------------------------------------------------------------------- #
def _run_standalone() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"FAIL {test.__name__}: {exc!r}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_run_standalone())
