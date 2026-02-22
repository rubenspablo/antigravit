from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from app.routers.auth import get_current_user
from app.services.prices import get_and_update_prices, normalize_prices

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")

def login_required(user = Depends(get_current_user)):
    if not user or not user.get("is_approved"):
        return None
    return user

@router.get("/")
async def dashboard_page(request: Request, user = Depends(login_required)):
    if not user:
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url="/auth/login")
        
    symbols = {
        "Ações": ["AAPL", "AMZN", "MSFT", "TSLA"],
        "FX": ["EURUSD", "GBPUSD", "USDCAD"],
        "Cripto": ["BTCUSD", "ETHUSD", "USDTUSD"]
    }
    return templates.TemplateResponse("dashboard/index.html", {
        "request": request,
        "user": user,
        "symbols": symbols
    })

@router.get("/api/prices")
async def get_prices(
    symbol: str = Query(...), 
    user = Depends(login_required)
):
    if not user:
        return JSONResponse(status_code=401, content={"error": "Não autorizado"})
        
    prices = get_and_update_prices(symbol)
    normalized = normalize_prices(prices)
    return normalized
