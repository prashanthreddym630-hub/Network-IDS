"""The API.

Run:  uvicorn app.main:app --app-dir backend --port 8020
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import websocket
from app.db.session import Base, engine
from app.routes import alerts, predict, stats
from app.services.inference import get_detector


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # creates any missing tables
    app.state.detector = get_detector()  # takes about 20 seconds
    yield


app = FastAPI(title="Intrusion Detection API", lifespan=lifespan)
for module in (predict, alerts, stats, websocket):
    app.include_router(module.router)
