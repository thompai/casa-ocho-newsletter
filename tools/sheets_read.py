"""Read a range from a Google Sheet and return values as JSON."""

import argparse
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]


def read_range(sheet_id: str, cell_range: str) -> dict:
    service = get_google_service("sheets", "v4", SCOPES)

    try:
        result = (
            service.spreadsheets()
            .values()
            .get(spreadsheetId=sheet_id, range=cell_range)
            .execute()
        )
    except Exception as e:
        error_exit(f"Sheets API error: {e}")

    values = result.get("values", [])
    return {
        "sheet_id": sheet_id,
        "range": result.get("range", cell_range),
        "row_count": len(values),
        "values": values,
    }


def main():
    parser = argparse.ArgumentParser(description="Read a Google Sheet range and return JSON.")
    parser.add_argument("--sheet-id", required=True, help="Google Sheet ID (from the URL)")
    parser.add_argument("--range", required=True, help="Cell range, e.g. 'Sheet1!A1:D10'")
    parser.add_argument("--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    result = read_range(args.sheet_id, args.range)
    output_result(result, args.output)


if __name__ == "__main__":
    main()
