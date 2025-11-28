import logging
# from imp import importlib
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from routes.api import router as api_router
from src.utils.models import User
from src.utils.database import engine


description = """
API helps you do awesome stuff. Hellow

"""
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables
    User.metadata.create_all(bind=engine)
    yield
    # Shutdown: add any teardown if needed

app = FastAPI(
    title="ILO API (odoo)",
    description=description,
    version="0.0.1",
    swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    lifespan=lifespan,
    # contact={
    #     "name": "rimang.id",
    #     "url": "http://rimang.id",
    #     "email": "edi@rimang.id",
    # },
)

origins = ["http://127.0.0.1:8000"]

app.add_middleware(
    CORSMiddleware,
    # allow_origins=origins,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

if __name__ == '__main__':
    # import uvicorn
    uvicorn.run("main:app", host='0.0.0.0', port=8001,
                log_level="info",
                reload=True)
    print("running")
