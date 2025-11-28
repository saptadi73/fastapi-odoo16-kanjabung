from fastapi import APIRouter
from starlette.responses import RedirectResponse
from src.endpoints import login
from src.endpoints import users
from src.endpoints import balance_sheet
from datetime import datetime

router = APIRouter()
router.include_router(login.router)
router.include_router(users.router)
router.include_router(balance_sheet.router)

