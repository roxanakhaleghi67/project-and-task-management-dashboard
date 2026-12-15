"""UI translations for the Project Performance Dashboard.

This module holds every user-facing string of the Streamlit app in English
(``en``) and Persian (``fa``).  It has no Streamlit import so it can be unit
tested on its own, and it can be reused for any other interface.

Usage::

    from i18n import t, LANGUAGES

    t("en", "app_title")
    t("fa", "error_missing_columns", columns="PV, EV")
"""

from __future__ import annotations

from typing import Dict

#: Language code -> label shown in the selector.
LANGUAGES: Dict[str, str] = {"en": "English", "fa": "فارسی"}

DEFAULT_LANGUAGE = "en"

STRINGS: Dict[str, Dict[str, str]] = {
    # ------------------------------------------------------------------ en
    "en": {
        "page_title": "Project Performance Dashboard",
        "app_title": "📊 Project Performance Dashboard",
        "sidebar_header": "🔧 Settings and uploads",
        "upload_project": "Project file (CSV / XLSX)",
        "upload_daily": "Daily-progress file (for the S-curve)",
        "guide_project": """
### 📂 Project file
Your Excel or CSV file must contain these columns:
- **Activity** → activity or task name
- **PV** → Planned Value
- **EV** → Earned Value
- **AC** → Actual Cost
- **Planned %** → planned progress (0–100)
- **Actual %** → actual progress (0–100)
⚠️ Column names must match exactly (spaces and letter case matter).
""",
        "guide_daily": """
### 📂 Daily-progress file (optional)
Your Excel or CSV file must contain these columns:
- **Date** → date (convertible to datetime)
- **Activity** → activity name
- **Planned_EV** → cumulative or daily planned EV
- **Actual_EV** → cumulative or daily actual EV
""",
        "warn_upload_project": "⚠️ Please upload the project file from the sidebar first.",
        "error_missing_columns": "❌ {message}  |  found: {columns}",
        "sub_project_status": "📊 Overall project status",
        "sub_variances": "📊 Variance indicators",
        "sub_tasks": "📋 Task status",
        "sub_cpi_spi": "🔎 CPI and SPI",
        "sub_management": "📌 Management analysis from the indicators",
        "sub_advice": "📌 Recommendations from the indicators",
        "sub_export": "⬇️ Report export",
        "sub_scurve": "📉 Project S-curve",
        "metric_progress": "Progress %",
        "metric_sv": "SV (Schedule Variance)",
        "metric_cv": "CV (Cost Variance)",
        "metric_vac": "VAC (Variance at Completion)",
        "delta_weak": "behind",
        "delta_good": "good",
        "delta_costly": "over budget",
        "delta_ok": "on budget",
        "delta_delayed": "delayed",
        "delta_ahead": "ahead",
        "delta_over": "over budget",
        "delta_under": "under budget",
        "delta_shortfall": "shortfall",
        "delta_surplus": "surplus",
        "multiselect_activities": "Select activities",
        "chart_tasks_progress": "Planned vs actual task progress",
        "chart_tasks_value": "Earned-value curve by task",
        "download_excel": "Download Excel",
        "download_pdf": "Download PDF",
        "pdf_unavailable": "PDF export unavailable: {error}",
        "invalid_daily": "❌ Invalid daily-progress file: {message}",
        "scurve_range": "S-curve period",
        "xaxis_date": "Date",
        "yaxis_cumulative": "Cumulative value",
        "scurve_planned": "Planned EV",
        "scurve_actual": "Actual EV",
        "info_scurve": "ℹ️ Upload a daily-progress file (or a project file) to see the S-curve.",
        "na": "N/A",
    },
    # ------------------------------------------------------------------ fa
    "fa": {
        "page_title": "داشبورد پروژه پیشرفته",
        "app_title": "📊 داشبورد پروژه پیشرفته",
        "sidebar_header": "🔧 تنظیمات و آپلود فایل",
        "upload_project": "فایل پروژه (CSV / XLSX)",
        "upload_daily": "فایل پیشرفت روزانه (برای S-Curve)",
        "guide_project": """
### 📂 راهنمای بارگذاری فایل پروژه:
فایل اکسل یا CSV شما باید شامل ستون‌های زیر باشد:
- **Activity** → نام فعالیت یا تسک پروژه
- **PV** → Planned Value (ارزش برنامه‌ریزی‌شده)
- **EV** → Earned Value (ارزش کسب‌شده)
- **AC** → Actual Cost (هزینه واقعی)
- **Planned %** → درصد پیشرفت برنامه‌ای
- **Actual %** → درصد پیشرفت واقعی
⚠️ نام ستون‌ها دقیقاً همین باشد (حساس به فاصله و حروف).
""",
        "guide_daily": """
### 📂 راهنمای بارگذاری فایل پیشرفت روزانه:
فایل اکسل یا CSV شما باید شامل ستون‌های زیر باشد:
- **Date** → تاریخ (قابل تبدیل به datetime)
- **Activity** → نام فعالیت
- **Planned_EV** → Planned cumulative EV یا مقدار روزانه
- **Actual_EV** → Actual cumulative EV یا مقدار روزانه
""",
        "warn_upload_project": "⚠️ لطفاً ابتدا فایل پروژه را از سایدبار بارگذاری کنید.",
        "error_missing_columns": "❌ {message}  |  موجود: {columns}",
        "sub_project_status": "📊 وضعیت کل پروژه",
        "sub_variances": "📊 شاخص‌های انحراف",
        "sub_tasks": "📋 وضعیت تسک‌ها",
        "sub_cpi_spi": "🔎 CPI و SPI",
        "sub_management": "📌 تحلیل مدیریتی بر اساس شاخص‌ها",
        "sub_advice": "📌 پیشنهادهای مدیریتی بر اساس شاخص‌ها",
        "sub_export": "⬇️ خروجی گزارش",
        "sub_scurve": "📉 S-Curve پروژه",
        "metric_progress": "Progress %",
        "metric_sv": "SV (انحراف زمانی)",
        "metric_cv": "CV (انحراف هزینه)",
        "metric_vac": "VAC (انحراف در تکمیل)",
        "delta_weak": "ضعیف",
        "delta_good": "خوب",
        "delta_costly": "پر هزینه",
        "delta_ok": "مناسب",
        "delta_delayed": "تاخیر",
        "delta_ahead": "زودتر",
        "delta_over": "هزینه بیشتر",
        "delta_under": "هزینه کمتر",
        "delta_shortfall": "کسری بودجه",
        "delta_surplus": "بودجه مازاد",
        "multiselect_activities": "انتخاب فعالیت‌ها",
        "chart_tasks_progress": "پیشرفت برنامه‌ای و واقعی تسک‌ها",
        "chart_tasks_value": "منحنی ارزش کسب‌شده تسک‌ها",
        "download_excel": "دانلود Excel",
        "download_pdf": "دانلود PDF",
        "pdf_unavailable": "خروجی PDF در دسترس نیست: {error}",
        "invalid_daily": "❌ فایل پیشرفت روزانه نامعتبر است: {message}",
        "scurve_range": "بازه زمانی S-Curve",
        "xaxis_date": "تاریخ",
        "yaxis_cumulative": "ارزش تجمعی",
        "scurve_planned": "Planned EV",
        "scurve_actual": "Actual EV",
        "info_scurve": "ℹ️ برای نمایش S-Curve، فایل روزانه آپلود کنید یا فایل پروژه بارگذاری شده باشد.",
        "na": "N/A",
    },
}


#: CSS injected into the Streamlit page to flip the whole layout right-to-left.
#: Only used for Persian; English keeps Streamlit's native left-to-right layout.
RTL_CSS = """
<style>
html, body, .stApp, [data-testid="stAppViewContainer"] { direction: rtl; }
[data-testid="stSidebar"] { direction: rtl; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] * { direction: rtl; text-align: right; }
[data-testid="stMetric"], [data-testid="stMetricLabel"] { direction: rtl; text-align: right; }
/* numbers stay left-to-right so a negative value reads -1532.15, not 1532.15- */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] [data-testid="stMarkdownContainer"],
[data-testid="stMetricValue"] [data-testid="stMarkdownContainer"] * { direction: ltr; text-align: right; unicode-bidi: isolate; }
label, .stSelectbox, .stFileUploader, .stMultiSelect, .stSlider { direction: rtl; text-align: right; }
[data-baseweb="select"], [data-baseweb="menu"] { direction: rtl; }
ul, ol { padding-right: 1.3rem; padding-left: 0; }
/* keep code, JSON and tables readable left-to-right */
.stApp code, .stApp pre { direction: ltr; text-align: left; }
.stApp table { direction: ltr; }
</style>
"""


def style_for(lang: str) -> str:
    """Return CSS to inject for ``lang``.

    Persian needs the layout flipped to right-to-left; other languages return
    an empty string so nothing is injected.  Kept here (not in the Streamlit
    file) so the behaviour is unit-testable without a browser.
    """
    return RTL_CSS if lang == "fa" else ""


def t(lang: str, key: str, **kwargs: object) -> str:
    """Return the ``key`` string in ``lang`` (falls back to the default language).

    Extra keyword arguments are interpolated with :meth:`str.format`.
    """
    table = STRINGS.get(lang) or STRINGS[DEFAULT_LANGUAGE]
    template = table.get(key)
    if template is None:
        template = STRINGS[DEFAULT_LANGUAGE].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template
