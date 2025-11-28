from sqlalchemy.orm import Session
from .models import User
from .schemas import UserCreate, UserUpdate

def create_user(db: Session, user: UserCreate):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        return None  # Username already registered
    new_user = User(
        user_id=user.userid,
        username=user.username,
        full_name=user.full_name,
        email=user.email,
        hashed_password=user.hashed_password,
        plain_password=user.plain_password,
        disabled=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def update_user(db: Session, username: str, user: UserUpdate):
    db_user = db.query(User).filter(User.username == username).first()
    if not db_user:
        return None  # User not found

    if user.full_name is not None:
        db_user.full_name = user.full_name
    if user.email is not None:
        db_user.email = user.email
    if user.password is not None:
        db_user.hashed_password = user.password  # Simpan langsung tanpa hash
    if user.disabled is not None:
        db_user.disabled = user.disabled

    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_username(db: Session, username: str):
    db_user = db.query(User).filter(User.username == username).first()  # Mengambil user berdasarkan username
    return db_user  # Mengembalikan objek User jika ditemukan, None jika tidak ditemukan

