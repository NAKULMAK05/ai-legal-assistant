import argparse
import os
import pandas as pd
from tools.sqlite_tool import IPCSqliteClient


def _load_csv(file_path: str) -> pd.DataFrame:
    try:
        return pd.read_csv(file_path, encoding="utf-8")
    except Exception:
        return pd.read_csv(file_path, encoding_errors="ignore", engine="python")


def _normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [str(c).strip().lower() for c in df.columns]
    required = {"section", "description", "offense", "punishment"}
    if not required.issubset(set(df.columns)):
        missing = required - set(df.columns)
        raise ValueError(f"Missing columns in CSV: {', '.join(sorted(missing))}")
    df = df[list(sorted(required))]
    df = df.fillna("")
    return df


def ingest_csv_sync(file_path: str | None = None) -> int:
    # Default to ../data/ipc_sections.csv relative to this file if not provided
    if not file_path:
        default = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "ipc_sections.csv"))
        file_path = default
    df = _normalize_df(_load_csv(file_path))
    rows = [
        {
            "section": str(row["section"]).strip(),
            "description": str(row["description"]).strip(),
            "offense": str(row["offense"]).strip(),
            "punishment": str(row["punishment"]).strip(),
        }
        for _, row in df.iterrows()
    ]
    client = IPCSqliteClient()  # ensures DB at backend/data/ipc.db
    count = client.upsert_many(rows)
    return count


async def ingest_csv(file_path: str | None = None) -> int:
    return ingest_csv_sync(file_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=False, help="Path to IPC CSV (Kaggle)")
    args = parser.parse_args()

    inserted = ingest_csv_sync(args.file)
    print({"inserted": inserted})