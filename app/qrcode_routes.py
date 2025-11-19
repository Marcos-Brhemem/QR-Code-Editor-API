from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid
import os

from .database import get_db
from .models import User, QRCode
from .schemas import QRCodeCreate, QRCodeUpdate, QRCodeOut
from .utils.qrcode_gen import generate_qr
from fastapi import Header, Depends

router = APIRouter(prefix="/qrcode")

BASE_URL = os.getenv("BASE_URL")


def get_current_user(
    token: str = Header(...),
    db: Session = Depends(get_db)
):
    from jose import jwt
    from jose.exceptions import JWTError

    try:
        payload = jwt.decode(
            token,
            os.getenv("SECRET_KEY"),
            algorithms=[os.getenv("ALGORITHM")]
        )
        
        email = payload.get("sub")
        return db.query(User).filter(User.email == email).first()
    except JWTError:
        return None

@router.post("/", response_model=QRCodeOut)
def create_qrcode(data: QRCodeCreate, token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    if not user:
        raise HTTPException(401, "Token inválido")

    url_id = uuid.uuid4().hex[:10]
    url = f"{BASE_URL}/public/{url_id}"

    qr = QRCode(
        title=data.title,
        data=data.data,
        url_id=url_id,
        owner_id=user.id
    )

    db.add(qr)
    db.commit()
    db.refresh(qr)

    generate_qr(url, f"qrcodes/{url_id}.png")

    return qr


@router.get("/{url_id}", response_model=QRCodeOut)
def get_qrcode(url_id: str, db: Session = Depends(get_db)):
    qr = db.query(QRCode).filter(QRCode.url_id == url_id).first()
    if not qr:
        raise HTTPException(404, "QR não encontrado")

    return qr


@router.put("/{url_id}", response_model=QRCodeOut)
def update_qrcode(url_id: str, data: QRCodeUpdate, token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    if not user:
        raise HTTPException(401, "Token inválido")

    qr = db.query(QRCode).filter(QRCode.url_id == url_id).first()
    if not qr:
        raise HTTPException(404, "QR não encontrado")

    if qr.owner_id != user.id:
        raise HTTPException(403, "Sem permissão")

    qr.title = data.title or qr.title
    qr.data = data.data or qr.data

    db.commit()
    db.refresh(qr)
    return qr
