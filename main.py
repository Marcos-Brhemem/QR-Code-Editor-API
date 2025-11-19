from fastapi import FastAPI
from app.database import Base, engine
from app.auth import router as auth_router
from app.qrcode_routes import router as qr_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="QR Code Editor API")

app.include_router(auth_router)
app.include_router(qr_router)
