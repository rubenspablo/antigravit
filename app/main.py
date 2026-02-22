# app/main.py

import sys
import os
import time
import json
from contextlib import asynccontextmanager

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from app.config import settings
from app.d1_client import init_db
from app.repositories.users import get_user_by_email, create_user, hash_password
from app.routers import auth, admin, dashboard

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializar Banco
    try:
        init_db()
        # Criar admin padrão se não existir
        admin_user = get_user_by_email(settings.APP_ADMIN_MAIL)
        if not admin_user:
            print(f"Criando administrador padrão: {settings.APP_ADMIN_MAIL}")
            create_user(
                email=settings.APP_ADMIN_MAIL,
                password_hash=hash_password(settings.APP_ADMIN_PASS),
                is_admin=True,
                is_approved=True
            )
    except Exception as e:
        print(f"Erro na inicialização: {e}")
    yield

app = FastAPI(
    title="FinDash FastAPI", 
    description="Aplicação financeira com D1 e Redis",
    lifespan=lifespan
)

# Static files
os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Incluir routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(dashboard.router)

@app.get("/")
async def root():
    return RedirectResponse(url="/auth/login")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.APP_PORT)
