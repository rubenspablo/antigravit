from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from app.routers.auth import get_current_user
from app.repositories.users import get_pending_users, get_all_users, approve_user, reject_user

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/templates")

def admin_required(user = Depends(get_current_user)):
    if not user or not user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores."
        )
    return user

@router.get("/")
async def admin_dashboard(request: Request, user = Depends(admin_required)):
    pending = get_pending_users()
    all_users = get_all_users()
    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "user": user,
        "pending": pending,
        "all_users": all_users
    })

@router.post("/approve/{user_id}")
async def approve(user_id: int, user = Depends(admin_required)):
    approve_user(user_id)
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/reject/{user_id}")
async def reject(user_id: int, user = Depends(admin_required)):
    reject_user(user_id)
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)
