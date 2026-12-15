"""Pure earned-value calculations for the Project Performance Dashboard.

This module deliberately has **no Streamlit / Plotly import**.  Keeping the
calculations independent from the UI lets the same code be reused headlessly
and unit-tested in CI without a running Streamlit server.

The Streamlit app (:mod:`PM3`) only orchestrates widgets and charts and calls
the functions here.
"""

from __future__ import annotations

from io import BytesIO
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- #
# Column contracts
# --------------------------------------------------------------------------- #
REQUIRED_COLUMNS: List[str] = ["Activity", "PV", "EV", "AC", "Planned %", "Actual %"]
DAILY_REQUIRED_COLUMNS: List[str] = ["Date", "Planned_EV", "Actual_EV"]
NUMERIC_COLUMNS: List[str] = ["PV", "EV", "AC", "Planned %", "Actual %"]

#: Header shown above the synthetic S-curve built from a project-only upload.
SYNTHETIC_START_DATE = "2025-09-01"


def missing_columns(
    df: pd.DataFrame, required: Sequence[str] = REQUIRED_COLUMNS
) -> List[str]:
    """Return the required columns that are absent from ``df``."""
    return [c for c in required if c not in df.columns]


def coerce_numeric(
    df: pd.DataFrame, columns: Sequence[str] = NUMERIC_COLUMNS
) -> pd.DataFrame:
    """Return a copy of ``df`` with ``columns`` forced to numeric (NaNs kept)."""
    out = df.copy()
    for c in columns:
        if c in out.columns:
            out[c] = pd.to_numeric(out[c], errors="coerce")
    return out


def prepare_project_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate an uploaded project table.

    Steps: strip column-name whitespace, check the required columns, coerce the
    numeric columns, then drop rows without a usable ``PV``/``EV``/``AC``.

    Raises:
        ValueError: if a required column is missing or no usable row remains.
    """
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]

    missing = missing_columns(out)
    if missing:
        raise ValueError("missing required columns: " + ", ".join(missing))

    out = coerce_numeric(out)
    out = out.dropna(subset=["PV", "EV", "AC"])
    if out.empty:
        raise ValueError("no usable rows left after numeric coercion")

    return out.reset_index(drop=True)


def project_indicators(df: pd.DataFrame) -> Dict[str, float]:
    """Compute the project-level earned-value indicators.

    ``BAC`` is derived from the total ``PV`` (see the README assumptions).
    Zero totals are handled without raising: a zero denominator yields ``0.0``
    for ``SPI``/``CPI`` and ``NaN`` for the forecast indicators.
    """
    total_pv = float(df["PV"].sum())
    total_ev = float(df["EV"].sum())
    total_ac = float(df["AC"].sum())

    spi = total_ev / total_pv if total_pv else 0.0
    cpi = total_ev / total_ac if total_ac else 0.0
    progress = (total_ev / total_pv * 100.0) if total_pv else 0.0

    bac = total_pv
    sv = total_ev - total_pv
    cv = total_ev - total_ac
    eac = total_ac + (bac - total_ev) / cpi if cpi else float("nan")
    etc = (eac - total_ac) if not np.isnan(eac) else float("nan")
    vac = (bac - eac) if not np.isnan(eac) else float("nan")

    return {
        "total_PV": total_pv,
        "total_EV": total_ev,
        "total_AC": total_ac,
        "progress": progress,
        "SPI": spi,
        "CPI": cpi,
        "BAC": bac,
        "SV": sv,
        "CV": cv,
        "EAC": eac,
        "ETC": etc,
        "VAC": vac,
    }


def add_task_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` with per-activity ``SPI`` and ``CPI`` columns."""
    out = df.copy()
    out["SPI"] = (out["EV"] / out["PV"].replace({0: np.nan})).fillna(0)
    out["CPI"] = (out["EV"] / out["AC"].replace({0: np.nan})).fillna(0)
    return out


def build_synthetic_daily(df: pd.DataFrame) -> pd.DataFrame:
    """Build a synthetic cumulative S-curve from a project-only upload."""
    return pd.DataFrame(
        {
            "Date": pd.date_range(SYNTHETIC_START_DATE, periods=len(df)),
            "Planned_EV": df["PV"].cumsum(),
            "Actual_EV": df["EV"].cumsum(),
        }
    )


def parse_daily_data(df_daily: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalise an uploaded daily-progress table.

    Raises:
        ValueError: if a required daily column is missing.
    """
    out = df_daily.copy()
    out.columns = [str(c).strip() for c in out.columns]

    missing = missing_columns(out, DAILY_REQUIRED_COLUMNS)
    if missing:
        raise ValueError("missing required columns: " + ", ".join(missing))

    out["Date"] = pd.to_datetime(out["Date"], errors="coerce")
    out = out.dropna(subset=["Date"])
    for c in ("Planned_EV", "Actual_EV"):
        out[c] = pd.to_numeric(out[c], errors="coerce")
    return out.reset_index(drop=True)


def summary_dataframe(indicators: Dict[str, float]) -> pd.DataFrame:
    """Turn the indicator mapping into the two-column report table."""
    order = ["progress", "SPI", "CPI", "SV", "CV", "EAC", "ETC", "VAC"]
    labels = {
        "progress": "Progress %",
        "SPI": "SPI",
        "CPI": "CPI",
        "SV": "SV",
        "CV": "CV",
        "EAC": "EAC",
        "ETC": "ETC",
        "VAC": "VAC",
    }
    return pd.DataFrame(
        {"Metric": [labels[k] for k in order], "Value": [indicators[k] for k in order]}
    )


def _managerial_advice_en(
    spi: float,
    cpi: float,
    sv: float,
    cv: float,
    eac: float,
    bac: float,
    vac: float,
    etc: float,
) -> List[str]:
    """English recommendations, mirroring :func:`managerial_advice`."""
    advices: List[str] = []

    if spi < 1:
        advices.append("⏰ The project is behind schedule. Suggestion: add resources to the critical activities.")
    elif spi > 1:
        advices.append("✅ The project is ahead of schedule. Suggestion: use the lead to reduce risk or expand scope.")
    else:
        advices.append("👌 The project is on schedule.")

    if cpi < 1:
        advices.append("💸 The project is over budget. Suggestion: control unnecessary costs or review the scope.")
    elif cpi > 1:
        advices.append("💰 The project is under budget. Suggestion: move freed resources to the delayed activities.")
    else:
        advices.append("👌 Costs are on plan.")

    if sv < 0:
        advices.append("⚠️ Some activities are delayed. Suggestion: review the schedule.")
    elif sv > 0:
        advices.append("📈 The project is ahead of schedule. Suggestion: manage risk and use the opportunity.")

    if cv < 0:
        advices.append("⚠️ Actual costs exceed the plan. Suggestion: reduce variable costs.")
    elif cv > 0:
        advices.append("📉 Costs are below forecast. Suggestion: assign the surplus to risk management.")

    if eac > bac:
        advices.append("❌ The project is forecast to finish over budget. Suggestion: request additional budget.")
    elif eac < bac:
        advices.append("✅ The project is forecast to finish under budget. Suggestion: carry the saving forward.")

    if vac < 0:
        advices.append("⚠️ A budget shortfall is likely at completion. Suggestion: review resources and costs.")
    elif vac > 0:
        advices.append("✅ A budget surplus is forecast. Suggestion: keep it for potential risks.")

    if not np.isnan(etc):
        if etc > (bac * 0.5):
            advices.append("⚠️ The cost to complete the remaining work is high. Suggestion: review the project scope.")
        else:
            advices.append("👌 The cost to complete is within an acceptable range.")

    return advices


def managerial_advice(indicators: Dict[str, float], lang: str = "fa") -> List[str]:
    """Return management recommendations derived from the indicators.

    ``lang`` is ``"fa"`` (default) or ``"en"``; an unknown value falls back to
    Persian.
    """
    spi = indicators["SPI"]
    cpi = indicators["CPI"]
    sv = indicators["SV"]
    cv = indicators["CV"]
    eac = indicators["EAC"]
    bac = indicators["BAC"]
    vac = indicators["VAC"]
    etc = indicators["ETC"]

    if lang == "en":
        return _managerial_advice_en(spi, cpi, sv, cv, eac, bac, vac, etc)

    advices: List[str] = []

    if spi < 1:
        advices.append("⏰ پروژه از برنامه زمان‌بندی عقب است. پیشنهاد: افزایش منابع در فعالیت‌های بحرانی.")
    elif spi > 1:
        advices.append("✅ پروژه جلوتر از برنامه است. پیشنهاد: استفاده از فرصت برای کاهش ریسک یا افزایش دامنه.")
    else:
        advices.append("👌 پروژه مطابق برنامه پیش می‌رود.")

    if cpi < 1:
        advices.append("💸 پروژه بیش‌بود هزینه دارد. پیشنهاد: کنترل هزینه‌های غیرضروری یا بازبینی دامنه.")
    elif cpi > 1:
        advices.append("💰 پروژه صرفه‌جویی در هزینه دارد. پیشنهاد: تخصیص منابع آزاد به فعالیت‌های عقب‌افتاده.")
    else:
        advices.append("👌 هزینه‌ها در سطح برنامه هستند.")

    if sv < 0:
        advices.append("⚠️ تأخیر زمانی در برخی فعالیت‌ها وجود دارد. پیشنهاد: بازنگری در برنامه زمان‌بندی.")
    elif sv > 0:
        advices.append("📈 پروژه جلوتر از برنامه است. پیشنهاد: مدیریت ریسک و استفاده از فرصت.")

    if cv < 0:
        advices.append("⚠️ هزینه‌های واقعی بیشتر از برنامه است. پیشنهاد: کاهش هزینه‌های متغیر.")
    elif cv > 0:
        advices.append("📉 هزینه کمتر از پیش‌بینی است. پیشنهاد: اختصاص بودجه مازاد به مدیریت ریسک.")

    if eac > bac:
        advices.append("❌ پیش‌بینی می‌شود پروژه با بیش‌بود هزینه پایان یابد. پیشنهاد: درخواست بودجه اضافی.")
    elif eac < bac:
        advices.append("✅ پیش‌بینی می‌شود پروژه زیر بودجه پایان یابد. پیشنهاد: استفاده از صرفه‌جویی در آینده.")

    if vac < 0:
        advices.append("⚠️ کسری بودجه در پایان پروژه محتمل است. پیشنهاد: بازنگری در منابع و هزینه‌ها.")
    elif vac > 0:
        advices.append("✅ بودجه اضافه پیش‌بینی می‌شود. پیشنهاد: نگهداشت آن برای ریسک‌های احتمالی.")

    if not np.isnan(etc):
        if etc > (bac * 0.5):
            advices.append("⚠️ هزینه تکمیل باقی‌مانده پروژه بالاست. پیشنهاد: بازبینی محدوده پروژه.")
        else:
            advices.append("👌 هزینه تکمیل پروژه در سطح قابل قبول است.")

    return advices


def build_excel_report(summary_df: pd.DataFrame, tasks_df: pd.DataFrame) -> bytes:
    """Return an in-memory ``.xlsx`` workbook with Summary and Tasks sheets."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary_df.to_excel(writer, index=False, sheet_name="Summary")
        tasks_df.to_excel(writer, index=False, sheet_name="Tasks")
    return buffer.getvalue()


def build_pdf_report(summary_df: pd.DataFrame) -> bytes:
    """Return a one-page PDF report of the summary indicators.

    ``reportlab`` is imported lazily so the module (and the tests) work even
    when the optional dependency is not installed.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas as _pdf_canvas

    buffer = BytesIO()
    pdf = _pdf_canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 800, "Project Performance Report")
    pdf.setFont("Helvetica", 10)

    y = 770
    for metric, value in summary_df.itertuples(index=False):
        try:
            text = f"{metric}: {round(float(value), 3)}"
        except (TypeError, ValueError):
            text = f"{metric}: {value}"
        pdf.drawString(50, y, text)
        y -= 16

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
