"""Streamlit UI for the Project Performance Dashboard.

All earned-value maths lives in :mod:`evm`.  This file only renders widgets and
charts, which keeps the calculations unit-testable without a browser.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import evm

st.set_page_config(page_title="داشبورد پروژه — S-Curve & EV", layout="wide")

st.title("📊 داشبورد پروژه پیشرفته")

st.sidebar.header("🔧 تنظیمات و آپلود فایل")
project_file = st.sidebar.file_uploader("فایل پروژه (CSV / XLSX)", type=["csv", "xlsx"], key="proj")
daily_file = st.sidebar.file_uploader("فایل پیشرفت روزانه (برای S-Curve)", type=["csv", "xlsx"], key="daily")


@st.cache_data
def read_file(uploaded):
    if uploaded is None:
        return None
    if uploaded.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded)
    return pd.read_excel(uploaded)


df = read_file(project_file)
df_daily = read_file(daily_file)

st.markdown("""
### 📂 راهنمای بارگذاری فایل پروژه:
فایل اکسل یا CSV شما باید شامل ستون‌های زیر باشد:
- **Activity** → نام فعالیت یا تسک پروژه  
- **PV** → Planned Value (ارزش برنامه‌ریزی‌شده)  
- **EV** → Earned Value (ارزش کسب‌ شده)  
- **AC** → Actual Cost (هزینه واقعی)  
- **Planned %** → درصد پیشرفت برنامه‌ای  
- **Actual %** → درصد پیشرفت واقعی  
⚠️ نام ستون‌ها دقیقاً همین باشد (حساس به فاصله و حروف).
""")

st.markdown("""
### 📂 راهنمای بارگذاری فایل پیشرفت روزانه:
فایل اکسل یا CSV شما باید شامل ستون‌های زیر باشد:
- **Date** → تاریخ (قابل تبدیل به datetime)  
- **Activity** → نام فعالیت  
- **Planned_EV** → Planned cumulative EV یا مقدار روزانه  
- **Actual_EV** → Actual cumulative EV یا مقدار روزانه  
""")

if df is None:
    st.warning("⚠️ لطفاً ابتدا فایل پروژه را از سایدبار بارگذاری کنید.")
else:
    try:
        df = evm.prepare_project_data(df)
    except ValueError as exc:
        st.error("❌ " + str(exc) + "  |  موجود: " + "، ".join(map(str, df.columns)))
        st.stop()

    indicators = evm.project_indicators(df)
    project_progress = indicators["progress"]
    project_SPI = indicators["SPI"]
    project_CPI = indicators["CPI"]
    BAC = indicators["BAC"]
    SV = indicators["SV"]
    CV = indicators["CV"]
    EAC = indicators["EAC"]
    ETC = indicators["ETC"]
    VAC = indicators["VAC"]

    # 📊 شاخص‌های کل پروژه
    st.subheader("📊 وضعیت کل پروژه")
    col1, col2, col3 = st.columns(3)
    col1.metric("Progress %", f"{round(project_progress, 2)}%")
    col2.metric("SPI", round(project_SPI, 2),
                delta="ضعیف" if project_SPI < 1 else "خوب",
                delta_color="inverse")
    col3.metric("CPI", round(project_CPI, 2),
                delta="پر هزینه" if project_CPI < 1 else "مناسب",
                delta_color="inverse")

    # ================== شاخص‌های انحراف ==================
    st.subheader("📊 شاخص‌های انحراف")
    col4, col5, col6 = st.columns(3)
    col4.metric("SV (Schedule Variance)", round(SV, 2),
                delta="تاخیر" if SV < 0 else "زودتر",
                delta_color="inverse")
    col5.metric("CV (Cost Variance)", round(CV, 2),
                delta="هزینه بیشتر" if CV < 0 else "هزینه کمتر",
                delta_color="inverse")
    col6.metric("VAC (Variance at Completion)", round(VAC, 2) if not np.isnan(VAC) else "N/A",
                delta="کسری بودجه" if VAC < 0 else "بودجه مازاد",
                delta_color="inverse")

    # ---- نمایش داده‌های تسک‌ها
    st.subheader("📋 وضعیت تسک‌ها")
    df = evm.add_task_indicators(df)
    st.dataframe(df)

    # ---- نمودار پیشرفت و هزینه تسک‌ها
    selected_activities = st.multiselect("انتخاب فعالیت‌ها", df["Activity"].tolist(), default=df["Activity"].tolist())
    df_filtered = df[df["Activity"].isin(selected_activities)]

    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.bar(df_filtered, x="Activity", y=["Planned %", "Actual %"], barmode="group", title="پیشرفت برنامه‌ای و واقعی تسک‌ها")
        st.plotly_chart(fig1, use_container_width=True)
    with col2:
        fig2 = px.line(df_filtered, x="Activity", y=["PV", "EV", "AC"], markers=True, title="منحنی ارزش کسب شده تسک‌ها")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🔎 CPI و SPI")
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=df_filtered["Activity"], y=df_filtered["CPI"], name="CPI"))
    fig3.add_trace(go.Bar(x=df_filtered["Activity"], y=df_filtered["SPI"], name="SPI"))
    fig3.update_layout(barmode="group")
    st.plotly_chart(fig3, use_container_width=True)

    # ================== تحلیل مدیریتی ==================
    st.subheader("📌 تحلیل مدیریتی بر اساس شاخص‌ها")

    col1, col2, col3 = st.columns(3)
    col1.metric("SV (Schedule Variance)", round(SV, 2))
    col2.metric("CV (Cost Variance)", round(CV, 2))
    col3.metric("VAC (Variance at Completion)", round(VAC, 2) if not np.isnan(VAC) else "N/A")

    # ================== پیشنهاد مدیریتی ==================
    st.subheader("📌 پیشنهادهای مدیریتی براساس شاخص‌ها")
    for advice in evm.managerial_advice(indicators):
        st.markdown(f"- {advice}")

    # ================== خروجی گزارش (Excel / PDF) ==================
    st.subheader("⬇️ خروجی گزارش")
    summary_df = evm.summary_dataframe(indicators)

    st.download_button("Download Excel", data=evm.build_excel_report(summary_df, df),
                       file_name="project_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    try:
        st.download_button("Download PDF", data=evm.build_pdf_report(summary_df),
                           file_name="project_report.pdf", mime="application/pdf")
    except Exception as exc:  # noqa: BLE001 - reportlab is optional
        st.caption(f"PDF export unavailable: {exc}")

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
        st.error("❌ فایل پیشرفت روزانه نامعتبر است: " + str(exc))
        df_daily = None

if df_daily is not None:
    date_options = sorted(df_daily["Date"].dt.date.unique().tolist())
    start_date, end_date = st.select_slider(
        "بازه زمانی S-Curve",
        options=date_options,
        value=(date_options[0], date_options[-1]),
    )
    df_s = df_daily[(df_daily["Date"].dt.date >= start_date) & (df_daily["Date"].dt.date <= end_date)]

    st.subheader("📉 S-Curve پروژه")
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=df_s["Date"], y=df_s["Planned_EV"], mode="lines+markers", name="Planned EV"))
    fig4.add_trace(go.Scatter(x=df_s["Date"], y=df_s["Actual_EV"], mode="lines+markers", name="Actual EV"))
    fig4.update_layout(xaxis_title="تاریخ", yaxis_title="ارزش تجمعی")
    st.plotly_chart(fig4, use_container_width=True)
else:
    st.info("ℹ️ برای نمایش S-Curve، فایل روزانه آپلود کنید یا فایل پروژه بارگذاری شده باشد.")
