import re
from pydantic import BaseModel, Field, field_validator

class UserCreate(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Укажи корректный email")
        return value.lower().strip()

class UserLogin(BaseModel):
    email: str
    password: str

class PaletteCreate(BaseModel):
    name: str = Field(default="Моя палитра", min_length=1, max_length=120)
    colors: list[str] = Field(min_length=1, max_length=10)

    @field_validator("colors")
    @classmethod
    def validate_colors(cls, values):
        pattern = re.compile(r"^#[0-9a-fA-F]{6}$")
        if not all(pattern.fullmatch(v) for v in values):
            raise ValueError("Каждый цвет должен быть в формате #RRGGBB")
        return [v.upper() for v in values]

class PaletteRename(BaseModel):
    name: str = Field(min_length=1, max_length=120)