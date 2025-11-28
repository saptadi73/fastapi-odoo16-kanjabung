from config.odooconnect import Settings
from fastapi import  APIRouter, Depends, Form
from src.models.login import LoginRequest, LoginResponse
from src.utils.odoo_rpc import odoo_jsonrpc_call
import logging.config
from src.utils.auth import authenticate_user, users_db, encode_credentials, refresh_access_token
from sqlalchemy.orm import Session
from src.utils.database import get_db
from src.utils.crud import create_user
from src.utils.schemas import UserCreate
from src.utils.models import User

logging.config.fileConfig('config/logging.conf')
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/login_auth",
    tags=["Login"],
)

from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/token", response_model=LoginResponse)
async def login(
    username: str = Form(""),  #
    password: str = Form(""),  #
    db: Session = Depends(get_db)
    ):
    try:
        config = Settings()
        print(f'[LOGIN] Attempting to authenticate user: {username}')
        logger.info('Attempting to authenticate user: %s', username)

        # user = await authenticate_user(db, username, password)
        # if not user:

        params = [config.ODATABASE, username, password, {}]

        results = await odoo_jsonrpc_call(config.ENDPOINT, "common", 'authenticate', params)
        print(f'[LOGIN] Odoo authentication result: {results}')
        
        if results and 'result' in results and results.get('result'):
            uid = results.get('result')
            print(f'[LOGIN] UID from Odoo: {uid}')
            
            # Truncate password to 72 bytes for bcrypt
            password_truncated = password[:72] if len(password) > 72 else password
            print(f'[LOGIN] Password length: {len(password)}, Truncated: {len(password_truncated)}')
            
            print(f'[LOGIN] Starting password hashing...')
            hashed_password = pwd_context.hash(password_truncated)
            print(f'[LOGIN] Password hashed successfully')
            
            # Truncate encoded credentials untuk plain_password juga
            encoded_creds = encode_credentials(username, password_truncated)
            print(f'[LOGIN] Credentials encoded, length: {len(encoded_creds)}')
            
            user = db.query(User).filter(User.username == username).first()
            if user:
                print('[LOGIN] User exists, updating...')
                setattr(user, 'user_id', uid)
                setattr(user, 'hashed_password', hashed_password)
                setattr(user, 'plain_password', encoded_creds)
                setattr(user, 'full_name', username)
                setattr(user, 'email', username)
                db.commit()
                db.refresh(user)
                print('[LOGIN] User updated successfully')
            else:
                print('[LOGIN] Creating new user...')
                users_db = UserCreate(
                    username= username,
                    userid= uid,
                    full_name= username,
                    email= username,
                    hashed_password= hashed_password,
                    plain_password= encoded_creds
                )
                user = create_user(db, user=users_db)
                print('[LOGIN] New user created successfully')

        else:
            response = LoginResponse(
                status="failed",
                description="login failed.",
                access_token=None
            )
            return response
        # --------------
        print('[LOGIN] Calling refresh_access_token...')
        access_token = await refresh_access_token(db, username)
        print(f'[LOGIN] Access token generated: {access_token}')
        response = LoginResponse(
            status="success",
            description="Successfully.",
            access_token=access_token
        )
        return response
    except Exception as e:
        print(f'[LOGIN ERROR] {str(e)}')
        import traceback
        traceback.print_exc()
        logger.error(f'Login error: {str(e)}', exc_info=True)
        response = LoginResponse(
            status="failed",
            description=f"Error: {str(e)}",
            access_token=None
        )
        return response
