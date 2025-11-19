from pydantic import BaseModel

class UserCreate(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class QRCodeCreate(BaseModel):
    title: str
    data: str

class QRCodeUpdate(BaseModel):
    title: str | None = None
    data: str | None = None

class QRCodeOut(BaseModel):
    id: int
    title: str
    data: str
    url_id: str

    class Config:
        orm_mode = True
