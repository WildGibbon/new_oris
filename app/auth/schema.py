from pydantic import BaseModel, Field, field_validator


class AuthForm(BaseModel):
    login: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=3, max_length=100)

    @field_validator("login")
    @classmethod
    def validate_login(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3 or not cleaned.replace("_", "").isalnum():
            raise ValueError("Login must be at least 3 letters, digits or _")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Password cannot be blank")
        return value
