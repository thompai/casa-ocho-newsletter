"""Write rows to a Google Sheet range. Input is a JSON file or stdin."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def write_range(sheet_id: str, cell_range: str, values: list[list]) -> dict:
    service = get_google_service("sheets", "v4", SCOPES)

    body = {"values": values}

    try:
        result = (
            service.spreadsheets()
            .values()
            .update(
                spreadsheetId=sheet_id,
                range=cell_range,
                valueInputOption="USER_ENTERED",
                body=body,
            )
            .execute()
        )
    except Exception as e:
        error_exit(f"Sheets API error: {e}")

    return {
        "sheet_id": sheet_id,
        "updated_range": result.get("updatedRange"),
        "updated_rows": result.get("updatedRows"),
        "updated_columns": result.get("updatedColumns"),
        "updated_cells": result.get("updatedCells"),
    }


def main():
    parser = argparse.ArgumentParser(description="Write rows to a Google Sheet range.")
    parser.add_argument("--sheet-id", required=True, help="Google Sheet ID (from the URL)")
    parser.add_argument("--range", required=True, help="Cell range, e.g. 'Sheet1!A1'")
    parser.add_argument(
        "--input",
        help="Path to JSON file containing a 2D array of values. Reads from stdin if omitted.",
    )
    parser.add_argument("--output", help="Optional path to write JSON result")
    args = parser.parse_args()

    if args.input:
        raw = Path(args.input).read_text(encoding="utf-8")
    else:
        raw = sys.stdin.read()

    try:
        values = json.loads(raw)
    except json.JSONDecodeError as e:
        error_exit(f"Invalid JSON input: {e}")

    if not isinstance(values, list):
        error_exit("Input must be a JSON array of arrays (2D table).")

    result = write_range(args.sheet_id, args.range, values)
    output_result(result, args.output)


if __name__ == "__main__":
    main()
