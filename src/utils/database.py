from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# DATABASE_URL = "postgresql://odooilopg:0dooil0SQLPASS@127.0.0.1:5432/api_ilo_mynilam"
DATABASE_URL = "postgresql://openpg:openpgpwd@127.0.0.1:5432/api_odoo"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency untuk mendapatkan sesi database di setiap permintaan
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
