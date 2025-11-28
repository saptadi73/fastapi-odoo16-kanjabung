import base64
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, OAuth2PasswordBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from .database import get_db
from .crud import get_user_by_username
from sqlalchemy.orm import Session
from .models import User
from typing import cast


def encode_credentials(username, password):
    credentials = f"{username}:{password}"
    encoded_credentials = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    return encoded_credentials

def decode_credentials(encoded_credentials):
    decoded_bytes = base64.b64decode(encoded_credentials)
    decoded_credentials = decoded_bytes.decode("utf-8")
    username, password = decoded_credentials.split(":")
    return password

SECRET_KEY = "ae8c6e65d08b2c3e01d5974dfeafad26b6d2904bb198fe2ef637e82c85cf1417"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 2 * 24 * 60  # 2880 menit (2 hari)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Simpan pengguna dummy untuk contoh
users_db = {}
auth_scheme = HTTPBearer()

def verify_password(plain_password, hashed_password):
    # Truncate password to 72 bytes for bcrypt
    password_truncated = plain_password[:72] if len(plain_password) > 72 else plain_password
    return pwd_context.verify(password_truncated, hashed_password)

async def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username=username)
    if user:
        if verify_password(password, user.hashed_password):
            return user
    return False

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# async def get_current_user(token: str = Depends(HTTPBearer())):
async def get_current_user(token: HTTPAuthorizationCredentials = Depends(auth_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token_str = token.credentials
        # Decode the JWT token
        # payload = jwt.decode(token_str, SECRET_KEY, algorithms=[ALGORITHM])
        user = db.query(User).filter(User.access_token == token_str).first()
        if not user:
            raise credentials_exception
        username = str(user.username)
    except JWTError:
        raise credentials_exception

    response  = {
        "username": user.username,
        "userid": user.user_id,
        "full_name": user.username,
        "email": user.username,
        "hashed_password": user.hashed_password,
        "plain_password": user.plain_password,
        "disabled": user.disabled
    }
    if user is None:
        raise credentials_exception
    await refresh_access_token(db, username)
    return response

async def refresh_access_token(db: Session, username: str):
    # Ambil user berdasarkan username
    user = db.query(User).filter(User.username == username).first()

    # Jika user tidak ditemukan
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # Cek apakah token sudah expired
    
    expiry = cast(datetime | None, user.access_token_expiry)
    if expiry is not None and not is_token_expired(expiry):
        # Jika token masih valid, tidak perlu buat yang baru
        setattr(user, 'access_token_expiry', datetime.now(timezone.utc) + access_token_expires)
        db.commit()
        return str(user.access_token)

    # Token sudah kadaluarsa, buat token baru
    access_token = create_access_token(data={"sub": username}, expires_delta=access_token_expires)

    # Update token di database
    setattr(user, 'access_token_expiry', datetime.now(timezone.utc) + access_token_expires)
    setattr(user, 'access_token', access_token)

    # Commit perubahan ke database
    db.commit()
    db.refresh(user)

    return access_token

def is_token_expired(expiry_time: datetime):
    # Bandingkan waktu saat ini dengan waktu kadaluwarsa
    now = datetime.now()
    if expiry_time.tzinfo is not None:
        expiry_time = expiry_time.replace(tzinfo=None)
    return now > expiry_time
