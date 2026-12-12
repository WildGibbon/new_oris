from pathlib import Path

import pandas as pd

from app.etl.repository import EtlRepository
from app.transaction.model import Transaction

SAMPLE_CSV = Path(__file__).resolve().parent.parent.parent / "data" / "sample" / "dataset_saml.csv"
REQUIRED_COLUMNS = {"tx_id", "step", "type", "amount", "nameOrig", "nameDest", "isFraud"}


class EtlService:
    def __init__(self, repo: EtlRepository):
        self._repo = repo

    def import_csv(self, file) -> int:
        df = pd.read_csv(
            file,
            dtype={"tx_id": str, "type": str, "nameOrig": str, "nameDest": str},
        )
        if not REQUIRED_COLUMNS.issubset(df.columns):
            raise ValueError("bad_columns")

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
            & df["amount"].notna()
            & (df["amount"] > 0)
            & df["isFraud"].isin([0, 1])
        )
        clean = df[valid].drop_duplicates(subset=["tx_id"]).copy()

        existing = self._repo.get_existing_tx_ids()
        clean = clean[~clean["tx_id"].isin(existing)]
        if len(clean) == 0:
            return 0

        next_row_id = self._repo.get_max_row_id() + 1
        clean["row_id"] = range(next_row_id, next_row_id + len(clean))
        clean["step"] = clean["step"].astype(int)
        clean["amount"] = clean["amount"].astype(float)
        clean["is_fraud"] = clean["isFraud"].astype(bool)
        clean = clean.rename(columns={"nameOrig": "name_orig", "nameDest": "name_dest"})
        clean = clean[["tx_id", "row_id", "step", "type", "amount", "name_orig", "name_dest", "is_fraud"]]

        transactions = [Transaction(**row) for row in clean.to_dict(orient="records")]
        return self._repo.add_transactions(transactions)
