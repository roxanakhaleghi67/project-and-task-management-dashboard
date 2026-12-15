"""Streamlit UI for the Project Performance Dashboard.

All earned-value maths lives in :mod:`evm` and every user-facing string lives in
:mod:`i18n`.  This file only wires widgets and charts to those two pure modules,
which keeps the calculations unit-testable without a browser and makes the
interface easy to translate.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import evm
import i18n

st.set_page_config(page_title="Project Performance Dashboard", layout="wide")

# --- language selection ---------------------------------------------------- #
lang = st.sidebar.selectbox(
    "Language / زبان",
    options=list(i18n.LANGUAGES),
    format_func=lambda code: i18n.LANGUAGES[code],
    index=list(i18n.LANGUAGES).index(i18n.DEFAULT_LANGUAGE),
)

# Right-to-left layout only for Persian: one CSS block, no per-element code.
st.markdown(i18n.style_for(lang), unsafe_allow_html=True)


def T(key, **kwargs):
    """Shorthand for :func:`i18n.t` in the selected language."""
    return i18n.t(lang, key, **kwargs)


st.title(T("app_title"))

# --- uploads --------------------------------------------------------------- #
st.sidebar.header(T("sidebar_header"))
project_file = st.sidebar.file_uploader(T("upload_project"), type=["csv", "xlsx"], key="proj")
daily_file = st.sidebar.file_uploader(T("upload_daily"), type=["csv", "xlsx"], key="daily")


@st.cache_data
def read_file(uploaded):
    if uploaded is None:
        return None
    if uploaded.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded)
    return pd.read_excel(uploaded)


df = read_file(project_file)
df_daily = read_file(daily_file)

st.markdown(T("guide_project"))
st.markdown(T("guide_daily"))

if df is None:
    st.warning(T("warn_upload_project"))
else:
    try:
        df = evm.prepare_project_data(df)
    except ValueError as exc:
        st.error(T("error_missing_columns", message=str(exc), columns=", ".join(map(str, df.columns))))
        st.stop()

    indicators = evm.project_indicators(df)
    project_progress = indicators["progress"]
    project_SPI = indicators["SPI"]
    project_CPI = indicators["CPI"]
    SV = indicators["SV"]
    CV = indicators["CV"]
    VAC = indicators["VAC"]

    # 📊 شاخص‌های کل پروژه
    st.subheader(T("sub_project_status"))
    col1, col2, col3 = st.columns(3)
    col1.metric(T("metric_progress"), f"{round(project_progress, 2)}%")
    col2.metric(
        "SPI",
        round(project_SPI, 2),
        delta=T("delta_weak") if project_SPI < 1 else T("delta_good"),
        delta_color="inverse",
    )
    col3.metric(
        "CPI",
        round(project_CPI, 2),
        delta=T("delta_costly") if project_CPI < 1 else T("delta_ok"),
        delta_color="inverse",
    )

    # ================== شاخص‌های انحراف ==================
    st.subheader(T("sub_variances"))
    col4, col5, col6 = st.columns(3)
    col4.metric(
        T("metric_sv"),
        round(SV, 2),
        delta=T("delta_delayed") if SV < 0 else T("delta_ahead"),
        delta_color="inverse",
    )
    col5.metric(
        T("metric_cv"),
        round(CV, 2),
        delta=T("delta_over") if CV < 0 else T("delta_under"),
        delta_color="inverse",
    )
    col6.metric(
        T("metric_vac"),
        round(VAC, 2) if not np.isnan(VAC) else T("na"),
        delta=T("delta_shortfall") if VAC < 0 else T("delta_surplus"),
        delta_color="inverse",
    )

    # ---- نمایش داده‌های تسک‌ها
    st.subheader(T("sub_tasks"))
    df = evm.add_task_indicators(df)
    st.dataframe(df)

    # ---- نمودار پیشرفت و هزینه تسک‌ها
    selected_activities = st.multiselect(
        T("multiselect_activities"), df["Activity"].tolist(), default=df["Activity"].tolist()
    )
    df_filtered = df[df["Activity"].isin(selected_activities)]

    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.bar(
            df_filtered,
            x="Activity",
            y=["Planned %", "Actual %"],
            barmode="group",
            title=T("chart_tasks_progress"),
        )
        st.plotly_chart(fig1, use_container_width=True)
    with col2:
        fig2 = px.line(
            df_filtered,
            x="Activity",
            y=["PV", "EV", "AC"],
            markers=True,
            title=T("chart_tasks_value"),
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader(T("sub_cpi_spi"))
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=df_filtered["Activity"], y=df_filtered["CPI"], name="CPI"))
    fig3.add_trace(go.Bar(x=df_filtered["Activity"], y=df_filtered["SPI"], name="SPI"))
    fig3.update_layout(barmode="group")
    st.plotly_chart(fig3, use_container_width=True)

    # ================== تحلیل مدیریتی ==================
    st.subheader(T("sub_management"))
    col1, col2, col3 = st.columns(3)
    col1.metric(T("metric_sv"), round(SV, 2))
    col2.metric(T("metric_cv"), round(CV, 2))
    col3.metric(T("metric_vac"), round(VAC, 2) if not np.isnan(VAC) else T("na"))

    # ================== پیشنهاد مدیریتی ==================
    st.subheader(T("sub_advice"))
    for advice in evm.managerial_advice(indicators, lang=lang):
        st.markdown(f"- {advice}")

    # ================== خروجی گزارش (Excel / PDF) ==================
    st.subheader(T("sub_export"))
    summary_df = evm.summary_dataframe(indicators)

    st.download_button(
        T("download_excel"),
        data=evm.build_excel_report(summary_df, df),
        file_name="project_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    try:
        st.download_button(
            T("download_pdf"),
            data=evm.build_pdf_report(summary_df),
            file_name="project_report.pdf",
            mime="application/pdf",
        )
    except Exception as exc:  # noqa: BLE001 - reportlab is optional
        st.caption(T("pdf_unavailable", error=exc))

# ================== S-Curve ==================
if df_daily is None and df is not None:
    # ساخت دادهٔ روزانه نمونه (جمع تجمعی) از روی دادهٔ پروژه
    try:
        df_daily = evm.build_synthetic_daily(df)
    except Exception:
        df_daily = None

if df_daily is not None:
    try:
        df_daily = evm.parse_daily_data(df_daily)
    except ValueError as exc:
        st.error(T("invalid_daily", message=str(exc)))
        df_daily = None

if df_daily is not None:
    date_options = sorted(df_daily["Date"].dt.date.unique().tolist())
    start_date, end_date = st.select_slider(
        T("scurve_range"),
        options=date_options,
        value=(date_options[0], date_options[-1]),
    )
    df_s = df_daily[
        (df_daily["Date"].dt.date >= start_date) & (df_daily["Date"].dt.date <= end_date)
    ]

    st.subheader(T("sub_scurve"))
    fig4 = go.Figure()
    fig4.add_trace(
        go.Scatter(x=df_s["Date"], y=df_s["Planned_EV"], mode="lines+markers", name=T("scurve_planned"))
    )
    fig4.add_trace(
        go.Scatter(x=df_s["Date"], y=df_s["Actual_EV"], mode="lines+markers", name=T("scurve_actual"))
    )
    fig4.update_layout(xaxis_title=T("xaxis_date"), yaxis_title=T("yaxis_cumulative"))
    st.plotly_chart(fig4, use_container_width=True)
else:
    st.info(T("info_scurve"))
