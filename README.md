# Project Performance Dashboard

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.39-FF4B4B)

A Python and Streamlit prototype for reviewing project progress and cost data from CSV or Excel
files. It brings earned value indicators, activity comparisons, cumulative progress curves and a
downloadable report into one interface.

## Live demo

[![Dashboard screenshot](docs/demo.png)](https://project-and-task-management-dashboard-jct9zt8dap57lnhkq3f52v.streamlit.app/)

**Try it:** <https://project-and-task-management-dashboard-jct9zt8dap57lnhkq3f52v.streamlit.app/> — upload
[`examples/project_sample.csv`](examples/project_sample.csv) and
[`examples/daily_progress_sample.csv`](examples/daily_progress_sample.csv) to see the full report.
The app is **bilingual**: it opens in **English** and you can switch to **Persian** in the sidebar.
Persian switches the whole layout to **right-to-left** (CSS injected from `i18n.style_for`).
(The app sleeps when idle; the first click wakes it in about a minute.)

**Status:** working prototype with a public hosted demo. Input validation, the project-only upload
path, Excel/PDF export and automated unit tests for the calculations are implemented.

## What it does

- Reads project and daily progress data from CSV/XLSX uploads.
- Validates the required columns and shows a clear message when one is missing.
- Displays planned value (PV), earned value (EV), and actual cost (AC).
- Calculates CPI, SPI, schedule variance, cost variance, EAC, ETC and VAC.
- Compares planned and actual activity progress with Plotly charts.
- Displays a cumulative progress curve from daily data, or a synthetic one from the project file.
- Exports the indicators and the task table as **Excel** and a one-page **PDF**.

The interface is bilingual (English / Persian), switched from the sidebar. The descriptions below
explain the file format and implementation.

## Run locally

From the repository root, create an isolated Python environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run PM3.py
```

On macOS/Linux, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

For the first trial, upload **both** sample files:

1. Project input: [examples/project_sample.csv](examples/project_sample.csv)
2. Daily input: [examples/daily_progress_sample.csv](examples/daily_progress_sample.csv)

The project file alone is also enough now: the app shows the indicators and builds a synthetic
S-curve from it.

### Docker

```bash
docker build -t evm-dashboard .
docker run -p 8501:8501 evm-dashboard
```

Then open <http://localhost:8501>.

## Input format

Project file:

| Column | Meaning |
| --- | --- |
| `Activity` | Activity name |
| `PV` | Planned value at the reporting date |
| `EV` | Earned value at the reporting date |
| `AC` | Actual cost at the reporting date |
| `Planned %` | Planned progress, on a 0–100 scale |
| `Actual %` | Actual progress, on a 0–100 scale |

Daily file:

| Column | Meaning |
| --- | --- |
| `Date` | Reporting date in `YYYY-MM-DD` format |
| `Activity` | Series/activity label |
| `Planned_EV` | Cumulative planned value |
| `Actual_EV` | Cumulative earned value, not actual cost |

Column names must match exactly (surrounding spaces are stripped). Use the same currency or budget
unit for all monetary values. The example data is entirely synthetic; see
[the sample data notes](examples/README.md).

## Sample arithmetic

For the supplied project file:

| Indicator | Expected arithmetic |
| --- | --- |
| Total PV | 100,000 |
| Total EV | 85,000 |
| Total AC | 94,000 |
| SPI = EV / PV | 0.85 |
| CPI = EV / AC | approximately 0.9043 |
| SV = EV − PV | −15,000 |
| CV = EV − AC | −9,000 |

These are checks on the sample inputs. The prototype derives BAC from total PV and labels EV/PV as
progress; state those assumptions yourself before using arbitrary reporting snapshots.

## Implementation

```mermaid
flowchart LR
    A[CSV or Excel] --> B[pandas parsing]
    B --> V[Column validation]
    V --> C[Project indicators]
    B --> D[Activity and daily charts]
    C --> E[Streamlit interface]
    D --> E
    C --> F[Excel / PDF export]
```

The implementation is split in three: [evm.py](evm.py) holds the pure earned-value
calculations (validation, indicators, S-curve, reporting), [i18n.py](i18n.py) holds every user-facing
string in English and Persian, and [PM3.py](PM3.py) is the Streamlit UI that wires the two together.
It uses pandas/NumPy for calculations, Plotly for charts, openpyxl for the Excel export and
reportlab for the PDF.

## Run the tests

The earned-value maths is isolated from the UI in [evm.py](evm.py), so it can be tested without a
running Streamlit server:

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

## Development priorities

Make the budget assumptions configurable and add per-activity forecasting. See [ROADMAP.md](ROADMAP.md)
for completion criteria.

Built by [Roxana Khaleghi](https://github.com/roxanakhaleghi67).