# Changelog

## Unreleased

### Added
- **Right-to-left layout for Persian.** Selecting Persian now flips the whole interface
  (sidebar, headings, metrics, lists) to RTL via one CSS block returned by `i18n.style_for`;
  English keeps the native left-to-right layout. Covered by a new test in `tests/test_i18n.py`.
- Bilingual interface (English / Persian) with a sidebar language switch, English by default.
  All UI strings live in the pure `i18n.py` module, and management advice is produced in the
  selected language. Covered by 6 new translation tests in `tests/test_i18n.py`.
- Input validation for the required columns, with a clear error message.
- Excel and PDF export of the indicators and the task table.
- `examples/` sample data and a project `ROADMAP.md`.
- Pure `evm.py` module with the earned-value logic, plus a `tests/` suite (16 tests) run in CI.
- `requirements-dev.txt` and a pytest step in the GitHub Actions workflow.

### Fixed
- Crash on the project-only upload path (a `None` value was indexed).
- Removed the deprecated `fillna(method="ffill")` call.

### Changed
- `requirements.txt` now pins versions and includes `reportlab`.
