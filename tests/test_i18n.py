"""Unit tests for the UI translations in :mod:`i18n`.

Runs under pytest in CI:

    python -m pytest -q
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import evm  # noqa: E402  (path set up above)
import i18n  # noqa: E402


def test_languages_have_identical_keys():
    en = set(i18n.STRINGS["en"])
    fa = set(i18n.STRINGS["fa"])
    assert en == fa, f"key mismatch: {sorted(en ^ fa)}"


def test_every_key_resolves_in_both_languages():
    for code in i18n.LANGUAGES:
        for key in i18n.STRINGS[code]:
            value = i18n.t(code, key)
            assert isinstance(value, str) and value.strip(), f"{code}:{key} is empty"


def test_unknown_language_falls_back_to_default():
    assert i18n.t("de", "app_title") == i18n.t(i18n.DEFAULT_LANGUAGE, "app_title")


def test_unknown_key_returns_the_key():
    assert i18n.t("en", "does_not_exist") == "does_not_exist"


def test_persian_injects_rtl_css_and_english_does_not():
    fa = i18n.style_for("fa")
    assert "direction: rtl" in fa and "<style>" in fa
    assert '[data-testid="stMetricValue"] [data-testid="stMarkdownContainer"] * { direction: ltr;' in fa
    assert i18n.style_for("en") == ""
    assert i18n.style_for("de") == ""  # unknown language: no direction change


def test_interpolation():
    out = i18n.t("en", "error_missing_columns", message="missing", columns="PV")
    assert "missing" in out and "PV" in out


def test_managerial_advice_supports_english_and_persian():
    indicators = {
        "SPI": 0.8, "CPI": 0.9, "SV": -5.0, "CV": -3.0,
        "EAC": 120.0, "BAC": 100.0, "VAC": -20.0, "ETC": 60.0,
    }
    en = evm.managerial_advice(indicators, lang="en")
    fa = evm.managerial_advice(indicators, lang="fa")
    assert len(en) == len(fa) >= 5
    joined = " ".join(en)
    assert "behind schedule" in joined
    assert "over budget" in joined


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
