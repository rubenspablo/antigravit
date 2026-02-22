from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from jose import JWTError, jwt
from app.config import settings
from app.repositories.users import get_user_by_email, create_user, verify_password, hash_password
from app.rate_limit import check_rate_limit, register_attempt, reset_attempts

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
        return get_user_by_email(email)
    except JWTError:
        return None

@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})

@router.post("/login")
async def login(
    request: Request,
    response: Response,
    email: str = Form(...),
    password: str = Form(...)
):
    ip = request.client.host
    is_blocked, time_left = check_rate_limit(ip, email)
    
    if is_blocked:
        return templates.TemplateResponse("auth/login.html", {
            "request": request,
            "error": f"Muitas tentativas. Tente novamente em {time_left // 60} minutos."
        })

    try:
        user = get_user_by_email(email)
        
        if not user or not verify_password(password, user["password_hash"]):
            register_attempt(ip, email)
            return templates.TemplateResponse("auth/login.html", {
                "request": request, 
                "error": "Email ou senha incorretos."
            })

        if not user["is_approved"]:
            return templates.TemplateResponse("auth/login.html", {
                "request": request,
                "error": "Sua conta aguarda aprovação do administrador."
            })

        reset_attempts(ip, email)
        access_token = create_access_token(data={"sub": user["email"]})
        
        resp = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        resp.set_cookie(key="access_token", value=access_token, httponly=True, samesite="lax")
        return resp
    except Exception as e:
        return templates.TemplateResponse("auth/login.html", {
            "request": request,
            "error": f"Erro de conexão com o banco de dados: {str(e)}. Verifique suas credenciais no .env."
        })

@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request})

@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    if password != confirm_password:
        return templates.TemplateResponse("auth/register.html", {
            "request": request,
            "error": "As senhas não coincidem."
        })

    try:
        if get_user_by_email(email):
            return templates.TemplateResponse("auth/register.html", {
                "request": request,
                "error": "Este email já está cadastrado."
            })

        create_user(email, hash_password(password), is_admin=False, is_approved=False)
        return templates.TemplateResponse("auth/login.html", {
            "request": request,
            "success": "Cadastro realizado! Aguarde a aprovação do administrador para logar."
        })
    except Exception as e:
        return templates.TemplateResponse("auth/register.html", {
            "request": request,
            "error": f"Erro ao realizar cadastro: {str(e)}. Verifique se as credenciais do D1 no .env estão corretas."
        })

@router.get("/logout")
async def logout():
    resp = RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    resp.delete_cookie("access_token")
    return resp
