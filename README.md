# Smart File Renamer

## Project Overview
Smart File Renamer is a Windows‑focused desktop application built with Python and CustomTkinter for safe, bulk file renaming. It provides a preview‑first workflow and pattern‑based naming so you can standardize filenames across large batches without manual edits. The app preserves file extensions, validates names for Windows compatibility, and writes a CSV audit log for each session.

## Features
- Pattern‑based renaming using `{text}`, `{date}`, `{time}`, and `{number}`
- Live preview before applying any changes
- Automatic de‑duplication for name collisions
- Optional move step to a destination folder
- CSV audit logging for traceability

## Requirements
- Windows 10/11
- Python 3.10+ (uses `Path | None` typing)
- Dependencies listed in `requirements.txt`

## Installation
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage Instructions
```powershell
python main.py
```
1. Select files (or a folder) to rename.
2. Build a pattern and supply required inputs.
3. Preview the generated names.
4. Choose a destination folder.
5. Click **Rename & Move** to apply changes.

## Pattern Tokens
- `{text}`: Custom text you provide.
- `{date}`: Date in `DD-MM-YYYY` (e.g., `20-06-2026`).
- `{time}`: `HH:MM` or `HH:MM AM/PM` (converted to filename‑safe format).
- `{number}`: Auto‑incrementing counter starting at 1.

## Pattern Examples
- `{text}_{number}` → `Project_1`, `Project_2`
- `{date}-{number}` → `20-06-2026-1`, `20-06-2026-2`
- `{text}_{date}_{time}_{number}` → `Project_20-06-2026_07-00PM_1`

## Workflow
1. Select files.
2. Define a pattern using tokens and separators.
3. Enter required values (text/date/time).
4. Preview all filenames to confirm results.
5. Rename and optionally move files to a destination folder.

## Logging Information
Each session generates a CSV log in `logs\` with:
- Original filename
- New filename
- Timestamp
- Source path
- Destination path
- Status

## Screenshots
Add screenshots to a `screenshots\` folder and reference them here.

## Troubleshooting
- **Pattern rejected:** Ensure at least one valid token is present.
- **Invalid filename:** Remove Windows‑invalid characters (`< > : " / \ | ? *`).
- **Reserved names:** Avoid `CON`, `PRN`, `AUX`, `NUL`, `COM1‑COM9`, `LPT1‑LPT9`.
- **No output files:** Verify the destination folder exists and you have permission.

## License
This project is licensed under the MIT License. See `LICENSE` for details.
