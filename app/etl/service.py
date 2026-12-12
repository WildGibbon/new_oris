from datetime import datetime
from pathlib import Path
from typing import Protocol

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_CSV = DATA_DIR / "sample" / "dataset_saml.csv"
REQUIRED_COLUMNS = {"tx_id", "step", "type", "amount", "nameOrig", "nameDest", "isFraud"}
MAX_UPLOAD_BYTES = 20 * 1024 * 1024


class EtlRepo(Protocol):
    def get_existing_tx_ids(self) -> set[str]:
        ...

    def get_max_row_id(self) -> int:
        ...

    def insert_transactions(self, rows: list[dict], batch_size: int = 5000) -> int:
        ...


class EtlService:
    def __init__(self, repo: EtlRepo):
        self._repo = repo

    def list_sources(self) -> list[str]:
        sources = ["sample"]
        if UPLOAD_DIR.exists():
            sources += sorted(path.name for path in UPLOAD_DIR.iterdir() if path.is_file())
        return sources

    def resolve_source(self, name: str) -> Path:
        if name:
            candidate = UPLOAD_DIR / Path(name).name
            if candidate.exists() and candidate.is_file():
                return candidate
        return SAMPLE_CSV

    def save_upload(self, filename: str | None, payload: bytes) -> str:
        if not filename:
            raise ValueError("nofile")
        if not filename.lower().endswith(".csv"):
            raise ValueError("notcsv")
        if not payload:
            raise ValueError("empty")
        if len(payload) > MAX_UPLOAD_BYTES:
            raise ValueError("big")

        safe_name = Path(filename).name
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        target_name = f"{stamp}_{safe_name}"
        (UPLOAD_DIR / target_name).write_bytes(payload)
        return target_name

    def extract_csv(self, path: Path) -> pd.DataFrame:
        df = pd.read_csv(
            path,
            dtype={"tx_id": str, "type": str, "nameOrig": str, "nameDest": str},
        )
        if not REQUIRED_COLUMNS.issubset(df.columns):
            raise ValueError(
                f"CSV must contain columns: {', '.join(sorted(REQUIRED_COLUMNS))}"
            )
        return df

    def transform(self, raw: pd.DataFrame, next_row_id: int) -> tuple[pd.DataFrame, int]:
        df = raw.copy()

        for col in ["tx_id", "type", "nameOrig", "nameDest"]:
            df[col] = df[col].fillna("").astype(str).str.strip()

        df["step"] = pd.to_numeric(df["step"], errors="coerce")
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df["isFraud"] = pd.to_numeric(df["isFraud"], errors="coerce")

        valid = (
            df["tx_id"].ne("")
            & df["type"].ne("")
            & df["nameOrig"].ne("")
            & df["nameDest"].ne("")
            & df["step"].notna()
            & (df["step"] >= 0)
            & (df["step"] % 1 == 0)
            & df["amount"].notna()
            & (df["amount"] > 0)
            & df["isFraud"].isin([0, 1])
        )

        rejected = int((~valid).sum())
        clean = df[valid].copy()
        dups = int(clean.duplicated(subset=["tx_id"], keep="first").sum())
        clean = clean.drop_duplicates(subset=["tx_id"], keep="first")

        if "row_id" in clean.columns and len(clean) > 0:
            parsed_row_id = pd.to_numeric(clean["row_id"], errors="coerce")
            fallback = pd.Series(range(next_row_id, next_row_id + len(clean)), index=clean.index)
            clean["row_id"] = parsed_row_id.fillna(fallback).astype(int)
        else:
            clean["row_id"] = range(next_row_id, next_row_id + len(clean))

        return clean, rejected + dups

    def load_transactions(self, clean: pd.DataFrame) -> int:
        existing_ids = self._repo.get_existing_tx_ids()
        new_df = clean[~clean["tx_id"].isin(existing_ids)]
        if len(new_df) == 0:
            return 0

        rows = [
            {
                "tx_id": row.tx_id,
                "row_id": int(row.row_id),
                "step": int(row.step),
                "type": row.type,
                "amount": float(row.amount),
                "name_orig": row.nameOrig,
                "name_dest": row.nameDest,
                "is_fraud": bool(int(row.isFraud)),
            }
            for row in new_df.itertuples(index=False)
        ]
        return self._repo.insert_transactions(rows)

    def run_etl(self, path: Path) -> dict:
        raw = self.extract_csv(path)
        clean, rejected = self.transform(raw, self._repo.get_max_row_id() + 1)
        inserted = self.load_transactions(clean)
        return {
            "extracted": len(raw),
            "inserted": inserted,
            "rejected": rejected,
        }
