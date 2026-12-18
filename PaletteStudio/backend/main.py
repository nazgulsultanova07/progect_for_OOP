from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .database import Base, engine
from .routers import auth, palettes, tools

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Palette Studio API",
    description="Генератор цветовых палитр, WCAG checker и design tokens",
    version="1.0.0",
)

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static"
)

app.include_router(auth.router)
app.include_router(palettes.router)
app.include_router(tools.router)

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{page}.html", include_in_schema=False)
def frontend_page(page: str):
    allowed = {
        "login",
        "register",
        "dashboard",
        "generator",
        "contrast",
        "tokens",
        "history"
    }

    if page not in allowed:
        return FileResponse(FRONTEND_DIR / "index.html")

    return FileResponse(FRONTEND_DIR / f"{page}.html")