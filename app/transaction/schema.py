from pydantic import BaseModel, Field, field_validator


class TransactionFilterSchema(BaseModel):
    tx_id: str | None = None
    tx_type: str | None = None
    fraud_only: bool = False
    page: int = Field(default=1, ge=1)

    @field_validator("tx_id", "tx_type")
    @classmethod
    def clean_empty(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class TicketCreateSchema(BaseModel):
    tx_id: str = Field(min_length=1, max_length=50)
    flagged_fraud: bool = False
    frozen: bool = False
    comment: str = Field(default="", max_length=500)

    @field_validator("tx_id")
    @classmethod
    def validate_tx_id(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Transaction ID is required")
        return cleaned

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, value: str) -> str:
        return value.strip()


class TicketUpdateSchema(BaseModel):
    flagged_fraud: bool = False
    frozen: bool = False
    comment: str = Field(default="", max_length=500)

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, value: str) -> str:
        return value.strip()
