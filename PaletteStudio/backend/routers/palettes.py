import json
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user
from ..models import Palette, User
from ..schemas import PaletteCreate, PaletteRename
from ..services.color_service import Color, ColorPalette
from ..services.export_service import (CSSTokenExporter, JSONTokenExporter,
                                       make_tokens)
from ..services.image_service import ImageProcessingError, KMeansExtractor

router = APIRouter(prefix="/api/palettes", tags=["Palettes"])

def serialize(palette: Palette):
    return {
        "id": palette.id,
        "name": palette.name,
        "colors": json.loads(palette.colors_json),
        "created_at": palette.created_at.isoformat(),
    }

@router.post("/extract")
async def extract_palette(
    image: UploadFile = File(...),
    count: int = Form(5),
    user: User = Depends(get_current_user),
):
    allowed_types = {
        "image/png",
        "image/jpeg",
        "image/webp",
    }
    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Поддерживаются PNG, JPEG и WEBP",
        )
    data = await image.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Максимальный размер — 8 МБ",
        )
    try:
        return {"colors": KMeansExtractor().extract(data, count)}
    except (ValueError, ImageProcessingError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

@router.post("")
def create_palette(
    payload: PaletteCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    colors = ColorPalette(Color(value) for value in payload.colors)
    item = Palette(
        name=payload.name,
        colors_json=json.dumps([color.hex for color in colors]),
        owner_id=user.id,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return serialize(item)

@router.get("")
def list_palettes(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items = (
        db.query(Palette)
        .filter(Palette.owner_id == user.id)
        .order_by(Palette.id.desc())
        .all()
    )
    return [serialize(item) for item in items]

def owned_palette(
    palette_id: int,
    db: Session,
    user: User,
):
    item = db.get(Palette, palette_id)
    if item is None or item.owner_id != user.id:
        raise HTTPException(
            status_code=404,
            detail="Палитра не найдена",
        )
    return item

@router.patch("/{palette_id}")
def rename_palette(
    palette_id: int,
    payload: PaletteRename,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = owned_palette(palette_id, db, user)
    item.name = payload.name
    db.commit()
    db.refresh(item)
    return serialize(item)

@router.delete("/{palette_id}")
def delete_palette(
    palette_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = owned_palette(palette_id, db, user)
    db.delete(item)
    db.commit()
    return {"message": "Палитра удалена"}

@router.get("/{palette_id}/tokens")
def palette_tokens(
    palette_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = owned_palette(palette_id, db, user)
    return make_tokens(json.loads(item.colors_json))

@router.get("/{palette_id}/export/{format_name}")
def export_palette(
    palette_id: int,
    format_name: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = owned_palette(palette_id, db, user)
    tokens = make_tokens(json.loads(item.colors_json))
    if format_name == "css":
        return {
            "content": CSSTokenExporter().export(tokens),
            "filename": "tokens.css",
        }
    if format_name == "json":
        return {
            "content": JSONTokenExporter().export(tokens),
            "filename": "tokens.json",
        }
    raise HTTPException(
        status_code=400,
        detail="Формат должен быть css или json",
    )