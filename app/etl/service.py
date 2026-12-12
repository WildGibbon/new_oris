import csv
import io
from pathlib import Path
from typing import Protocol, TextIO

from pydantic import ValidationError

from app.etl.schema import TransactionRowSchema

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
REQUIRED_COLUMNS = {"tx_id", "step", "type", "amount", "nameOrig", "nameDest", "isFraud"}


class EtlRepo(Protocol):
    def get_existing_tx_ids(self) -> set[str]:
        ...

    def get_max_row_id(self) -> int:
        ...

    def insert_transactions(self, rows: list[dict], batch_size: int = 5000) -> int:
        ...


class EtlService:
    def __init__(self, repo: EtlRepo, data_dir: Path = DATA_DIR):
        self._repo = repo
        self._data_dir = data_dir

    def list_csv_files(self) -> list[str]:
        if not self._data_dir.exists():
            return []
        return sorted(path.name for path in self._data_dir.glob("*.csv"))

    def import_from_text(self, stream: TextIO) -> dict:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"CSV must contain columns: {', '.join(sorted(REQUIRED_COLUMNS))}"
            )

        existing_ids = self._repo.get_existing_tx_ids()
        next_row_id = self._repo.get_max_row_id() + 1

        rows_to_insert: list[dict] = []
        skipped_existing = 0
        skipped_invalid = 0

        for raw in reader:
            tx_id = (raw.get("tx_id") or "").strip()
            if tx_id in existing_ids:
                skipped_existing += 1
                continue

            raw_row_id = (raw.get("row_id") or "").strip()
            row_id_val = raw_row_id if raw_row_id else next_row_id

            try:
                validated = TransactionRowSchema(
                    tx_id=raw.get("tx_id") or "",
                    row_id=row_id_val,
                    step=raw.get("step"),
                    type=raw.get("type") or "",
                    amount=raw.get("amount"),
                    nameOrig=raw.get("nameOrig") or "",
                    nameDest=raw.get("nameDest") or "",
                    isFraud=raw.get("isFraud"),
                )
            except (ValidationError, TypeError, ValueError):
                skipped_invalid += 1
                continue

            existing_ids.add(validated.tx_id)
            next_row_id += 1
            rows_to_insert.append(
                {
                    "tx_id": validated.tx_id,
                    "row_id": validated.row_id,
                    "step": validated.step,
                    "type": validated.type,
                    "amount": validated.amount,
                    "name_orig": validated.nameOrig,
                    "name_dest": validated.nameDest,
                    "is_fraud": bool(validated.isFraud),
                }
            )

        inserted = self._repo.insert_transactions(rows_to_insert)
        return {
            "inserted": inserted,
            "skipped_existing": skipped_existing,
            "skipped_invalid": skipped_invalid,
        }

    def import_from_folder(self, filename: str) -> dict:
        clean_name = Path(filename.strip()).name
        if clean_name not in self.list_csv_files():
            raise ValueError(f"File '{clean_name}' not found in data/")

        file_path = self._data_dir / clean_name
        with file_path.open("r", encoding="utf-8", newline="") as file:
            return self.import_from_text(file)

    def import_upload(self, filename: str, content: bytes) -> dict:
        if not filename or not filename.lower().endswith(".csv"):
            raise ValueError("Only .csv files are supported")
        if not content:
            raise ValueError("Uploaded file is empty")

        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError("File must be UTF-8 encoded")

        return self.import_from_text(io.StringIO(text))
