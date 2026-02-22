from datetime import datetime
from passlib.context import CryptContext
from app.d1_client import execute_sql

pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    default="pbkdf2_sha256",
    deprecated="auto",
)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)

def create_user(email: str, password_hash: str, is_admin: bool = False, is_approved: bool = False):
    sql = """
    INSERT INTO users (email, password_hash, is_admin, is_approved, created_at)
    VALUES (?, ?, ?, ?, ?)
    """
    params = [email, password_hash, 1 if is_admin else 0, 1 if is_approved else 0, datetime.now().isoformat()]
    return execute_sql(sql, params)

def get_user_by_email(email: str):
    sql = "SELECT * FROM users WHERE email = ?"
    result = execute_sql(sql, [email])
    results = result.get("results", [])
    return results[0] if results else None

def get_all_users():
    sql = "SELECT id, email, is_admin, is_approved, created_at FROM users ORDER BY created_at DESC"
    result = execute_sql(sql)
    return result.get("results", [])

def get_pending_users():
    sql = "SELECT id, email, created_at FROM users WHERE is_approved = 0 ORDER BY created_at DESC"
    result = execute_sql(sql)
    return result.get("results", [])

def approve_user(user_id: int):
    sql = "UPDATE users SET is_approved = 1 WHERE id = ?"
    return execute_sql(sql, [user_id])

def reject_user(user_id: int):
    sql = "DELETE FROM users WHERE id = ?"
    return execute_sql(sql, [user_id])
