from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import socketio
import uvicorn
import os

from app.database import get_db, engine
from app.models import Base
from app.auth import router as auth_router
from app.processing import router as processing_router
from app.payments import router as payments_router
from app.cloud import router as cloud_router
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SnapMemories API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=settings.CORS_ORIGINS
)
socket_app = socketio.ASGIApp(sio, app)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(processing_router, prefix="/api/process", tags=["processing"])
app.include_router(payments_router, prefix="/api/payments", tags=["payments"])
app.include_router(cloud_router, prefix="/api/cloud", tags=["cloud"])

@app.get("/")
async def root():
    return {"status": "operational", "service": "SnapMemories API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:socket_app", host="0.0.0.0", port=8000, reload=True)
