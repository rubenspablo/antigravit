import redis
import time
from app.config import settings

# Conexão com Redis
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    print(f"Erro ao conectar ao Redis: {e}")
    redis_client = None

def get_login_attempts_key(ip: str, email: str) -> str:
    return f"login_attempts:{ip}:{email}"

def check_rate_limit(ip: str, email: str, max_attempts: int = 5, window_seconds: int = 900) -> tuple[bool, int]:
    """
    Verifica se o usuário/IP excedeu o limite de tentativas.
    Retorna (esta_bloqueado, tempo_restante).
    """
    if redis_client is None:
        return False, 0

    try:
        key = get_login_attempts_key(ip, email)
        attempts = redis_client.get(key)
        
        if attempts and int(attempts) >= max_attempts:
            ttl = redis_client.ttl(key)
            return True, max(0, ttl)
    except Exception as e:
        print(f"Erro ao consultar Redis: {e}")
    
    return False, 0

def register_attempt(ip: str, email: str, window_seconds: int = 900):
    """
    Registra uma tentativa falha de login.
    """
    if redis_client is None:
        return

    try:
        key = get_login_attempts_key(ip, email)
        attempts = redis_client.get(key)
        
        if attempts:
            redis_client.incr(key)
        else:
            redis_client.set(key, 1, ex=window_seconds)
    except Exception as e:
        print(f"Erro ao registrar no Redis: {e}")

def reset_attempts(ip: str, email: str):
    """
    Limpa as tentativas após um login bem-sucedido.
    """
    if redis_client is None:
        return
        
    try:
        key = get_login_attempts_key(ip, email)
        redis_client.delete(key)
    except Exception as e:
        print(f"Erro ao resetar Redis: {e}")
