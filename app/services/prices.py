import requests
from datetime import datetime, date
from app.config import settings
from app.repositories.prices import get_latest_price_date, save_prices, get_prices_by_symbol

BASE_URL = "https://financialmodelingprep.com/stable/historical-price-eod/full"

def fetch_eod_close_from_fmp(symbol: str, days: int = 365):
    params = {
        "symbol": symbol,
        "timeseries": days,
        "apikey": settings.FMP_API_KEY
    }
    try:
        r = requests.get(BASE_URL, params=params, timeout=30)
        r.raise_for_status()
        js = r.json()
        
        # FMP sometimes returns a list or a dict with historical key
        hist = js if isinstance(js, list) else js.get("historical", [])
        
        data = []
        for item in hist:
            d = item.get("date")
            c = item.get("close")
            if d and c is not None:
                data.append({"symbol": symbol, "date": d, "close": float(c)})
        
        # FMP data is usually descending date, we want ascending for DB consistency or just save as is
        return data
    except Exception as e:
        print(f"Erro ao buscar dados na FMP para {symbol}: {e}")
        return []

def get_and_update_prices(symbol: str):
    """
    Busca preços no D1. Se desatualizado (última data < hoje), busca na FMP e salva.
    Garante no máximo 1 chamada por dia por símbolo.
    """
    latest_date_str = get_latest_price_date(symbol)
    today_str = date.today().isoformat()
    
    # Se não existe ou a última data é anterior a hoje, atualizamos
    if not latest_date_str or latest_date_str < today_str:
        print(f"Atualizando preços para {symbol}...")
        new_prices = fetch_eod_close_from_fmp(symbol)
        if new_prices:
            # Filtramos apenas datas que não temos (se houver histórico parcial)
            # Para simplificar e seguindo o requisito, salvamos o novo set
            # Mas idealmente deletamos o antigo ou fazemos upsert
            if latest_date_str:
                # Se já temos algo, só pegamos o que é novo
                new_prices = [p for p in new_prices if p['date'] > latest_date_str]
            
            save_prices(new_prices)
    
    # Retorna os dados do D1 (repositório da verdade)
    return get_prices_by_symbol(symbol)

def normalize_prices(prices: list):
    """
    Normaliza a série de preços base=100.
    100 = primeiro valor válido.
    """
    if not prices:
        return []
    
    # Assumindo que prices estão ordenados por data ASC de get_prices_by_symbol
    base_price = float(prices[0]['close'])
    if base_price == 0:
        return prices
        
    normalized = []
    for p in prices:
        norm_close = (float(p['close']) / base_price) * 100
        normalized.append({
            "date": p['date'],
            "close": round(norm_close, 2),
            "original_close": p['close']
        })
    return normalized
