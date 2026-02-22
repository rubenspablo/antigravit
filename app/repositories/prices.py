from datetime import datetime
from app.d1_client import execute_sql

def get_prices_by_symbol(symbol: str):
    sql = "SELECT date, close FROM prices WHERE symbol = ? ORDER BY date ASC"
    result = execute_sql(sql, [symbol])
    return result.get("results", [])

def get_latest_price_date(symbol: str):
    sql = "SELECT MAX(date) as last_date FROM prices WHERE symbol = ?"
    result = execute_sql(sql, [symbol])
    results = result.get("results", [])
    if results and results[0].get("last_date"):
        return results[0]["last_date"]
    return None

def save_prices(prices_list: list):
    """
    Salva uma lista de preços no D1.
    prices_list: list of dicts {'symbol': str, 'date': str, 'close': float}
    """
    if not prices_list:
        return
        
    created_at = datetime.now().isoformat()
    # Como o REST API do D1 pode ter limites, vamos inserir um por um ou em pequenos batches
    # Para simplificar e garantir estabilidade, faremos um loop (embora menos eficiente)
    for p in prices_list:
        sql = "INSERT INTO prices (symbol, date, close, created_at) VALUES (?, ?, ?, ?)"
        params = [p['symbol'], p['date'], p['close'], created_at]
        execute_sql(sql, params)
