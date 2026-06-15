# Workflow: Google Sheets Report

## Objective
Read data from a Google Sheet, transform or analyze it, and write results back to the same or a different sheet.

## Required Inputs
- `sheet_id` — the Google Sheet ID (the long string in the sheet's URL between `/d/` and `/edit`)
- `read_range` — the cell range to read, e.g. `Sheet1!A1:F100`
- `write_range` — where to write results (can be a different tab or sheet)
- `task` — what to do with the data (e.g. "summarize by category", "add a totals row", "flag rows where column C > 100")

## Tools
- `tools/sheets_read.py` — read data
- `tools/sheets_write.py` — write data

## Steps

1. **Read the source data**
   ```
   python tools/sheets_read.py --sheet-id <ID> --range "<read_range>" --output .tmp/sheet_data.json
   ```

2. **Inspect the structure**
   - Check `values[0]` for headers.
   - Note any empty rows, inconsistent formatting, or merged cells (merged cells are not handled by the API — they appear as empty in the affected range).

3. **Transform the data**
   - Process the `values` array in memory (Python list of lists).
   - Build the output as a 2D array (list of lists) for writing back.

4. **Write results**
   Save the transformed data to a JSON file, then write it:
   ```
   python tools/sheets_write.py --sheet-id <ID> --range "<write_range>" --input .tmp/output_rows.json
   ```

5. **Confirm and share**
   - Report the `updated_cells` count from the write result.
   - Provide the sheet URL so the user can verify: `https://docs.google.com/spreadsheets/d/<sheet_id>/edit`

## Expected Output (write result)
```json
{
  "sheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms",
  "updated_range": "Results!A1:D20",
  "updated_rows": 20,
  "updated_columns": 4,
  "updated_cells": 80
}
```

## Edge Cases

**Empty range**
- If `values` is an empty array, the range exists but has no data. Confirm the range with the user before proceeding.

**Sheet ID confusion**
- Sheet ID is the URL segment between `/d/` and `/edit`.
- Tab/sheet name goes in the range string: `SheetName!A1:Z100`. Use single quotes around tab names with spaces: `'My Sheet'!A1:Z`.

**Writing overwrites existing data**
- `sheets_write.py` uses `UPDATE` (not append). Confirm the target range is either empty or intentionally overwritable before writing.

**Large datasets**
- The Sheets API has a 10MB request limit. For very large writes, batch into chunks of ~5,000 rows.

## Notes
- `valueInputOption=USER_ENTERED` means formulas like `=SUM(A1:A10)` written as strings will be evaluated by Sheets.
- Final deliverables should live in Google Sheets, not in `.tmp/`. The `.tmp/` files are just processing intermediates.
