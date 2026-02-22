import requests
import json
from app.config import settings

def execute_sql(sql: str, params: list | None = None) -> dict:
    """
    Executa comandos SQL no Cloudflare D1 via REST API.
    """
    url = f"https://api.cloudflare.com/client/v4/accounts/{settings.CF_ACCOUNT_ID}/d1/database/{settings.CF_D1_DB_ID}/query"
    
    headers = {
        "Authorization": f"Bearer {settings.CF_D1_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "sql": sql,
        "params": params or []
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if not result.get("success"):
            error_msg = result.get("errors", [{"message": "Erro desconhecido"}])[0].get("message")
            raise Exception(f"Erro no D1: {error_msg}")
            
        # O D1 retorna uma lista de resultados por query
        # Pegamos o primeiro resultado pois enviamos apenas uma query por vez
        return result.get("result", [{}])[0]
        
    except requests.exceptions.HTTPError as e:
        try:
            err_json = e.response.json()
            err_msg = err_json.get("errors", [{}])[0].get("message", str(e))
            raise Exception(f"Erro HTTP no D1: {err_msg}")
        except:
            raise Exception(f"Erro HTTP no D1: {str(e)}")
    except Exception as e:
        raise Exception(f"Erro ao comunicar com D1: {str(e)}")

def init_db():
    """
    Inicializa as tabelas necessárias no D1.
    """
    tabela_users = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        is_admin INTEGER NOT NULL DEFAULT 0,
        is_approved INTEGER NOT NULL DEFAULT 0,
        created_at TEXT
    );
    """
    
    tabela_prices = """
    CREATE TABLE IF NOT EXISTS prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT NOT NULL,
        date TEXT NOT NULL,
        close REAL NOT NULL,
        created_at TEXT
    );
    """
    
    print("Iniciando criação de tabelas no D1...")
    execute_sql(tabela_users)
    execute_sql(tabela_prices)
    print("Tabelas verificadas/criadas com sucesso.")
