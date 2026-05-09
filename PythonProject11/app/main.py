from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.analyze import router as analyze_router
from app.web.routes import router as web_router

app = FastAPI(title="dj-log-agent")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(web_router)
app.include_router(analyze_router, prefix="/api/v1")
