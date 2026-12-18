import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ..dependencies import get_current_user
from ..models import User
from ..services.color_service import Color
from ..services.export_service import (
    CSSTokenExporter,
    JSONTokenExporter,
    make_tokens,
)
from ..services.wcag_service import WCAGChecker

router = APIRouter(prefix="/api", tags=["Color tools"])

class ContrastRequest(BaseModel):
    foreground: str
    background: str

class TokensRequest(BaseModel):
    colors: list[str]

@router.post("/wcag/check")
def check_contrast(
    payload: ContrastRequest,
    user: User = Depends(get_current_user),
):
    try:
        return WCAGChecker.check(
            payload.foreground,
            payload.background,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

@router.post("/tokens")
def create_tokens(
    payload: TokensRequest,
    user: User = Depends(get_current_user),
):
    if not 1 <= len(payload.colors) <= 10:
        raise HTTPException(
            status_code=400,
            detail="Нужно указать от 1 до 10 цветов",
        )
    try:
        for value in payload.colors:
            Color(value)
        return make_tokens(
            [value.upper() for value in payload.colors]
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

@router.post("/export")
def export_tokens(
    payload: TokensRequest,
    format_name: str = "css",
    user: User = Depends(get_current_user),
):
    tokens = make_tokens(payload.colors)
    exporter = (
        CSSTokenExporter()
        if format_name == "css"
        else JSONTokenExporter()
    )
    return {"content": exporter.export(tokens)}

@router.get("/color-name/{hex_value}")
async def color_name(
    hex_value: str,
    user: User = Depends(get_current_user),
):
    try:
        normalized_hex = hex_value.lstrip("#").upper()
        # Проверяем корректность HEX-кода.
        Color("#" + normalized_hex)
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://www.thecolorapi.com/id",
                params={"hex": normalized_hex},
            )
            response.raise_for_status()
            data = response.json()
            name = data.get("name", {}).get("value")
            if name:
                return {"name": name}
            return {"name": "Название не найдено"}
    except ValueError:
        return {"name": "Некорректный HEX-код"}
    except httpx.HTTPError:
        return {"name": "Название временно недоступно"}