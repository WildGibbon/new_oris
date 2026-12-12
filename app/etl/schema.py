from pydantic import BaseModel, Field, field_validator


class TransactionRowSchema(BaseModel):
    tx_id: str = Field(min_length=1, max_length=50)
    row_id: int = Field(ge=0)
    step: int = Field(ge=0)
    type: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0)
    nameOrig: str = Field(min_length=1, max_length=50)
    nameDest: str = Field(min_length=1, max_length=50)
    isFraud: int = Field(ge=0, le=1)

    @field_validator("tx_id", "type", "nameOrig", "nameDest")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Empty value")
        return cleaned
