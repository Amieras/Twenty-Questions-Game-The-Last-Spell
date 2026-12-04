import hashlib, hmac, os, secrets
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from sqlalchemy.orm import Session
from .database import get_db
from .models import User

ITERATIONS = 310_000
bearer = HTTPBearer(auto_error=False)
def _serializer():
    secret=os.getenv("APP_SECRET_KEY", "development-only-change-me")
    return URLSafeTimedSerializer(secret, salt="mystery-club-auth")
def hash_password(password: str) -> str:
    salt=secrets.token_hex(16); digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt}${digest.hex()}"
def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, rounds, salt, expected=stored.split("$",3)
        if algorithm!="pbkdf2_sha256": return False
        actual=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),int(rounds)).hex()
        return hmac.compare_digest(actual,expected)
    except (ValueError,TypeError): return False
def create_access_token(user_id:int, token_version:int=0): return _serializer().dumps({"sub":str(user_id),"ver":token_version,"purpose":"access"})
def read_token(token:str,purpose:str,max_age:int=604800):
    try:
        data=_serializer().loads(token,max_age=max_age)
        return data if data.get("purpose")==purpose else None
    except (BadSignature,SignatureExpired): return None
def _fernet():
    key=os.getenv("BYOK_ENCRYPTION_KEY", "")
    if not key: raise RuntimeError("BYOK_ENCRYPTION_KEY is not configured.")
    return Fernet(key.encode())
def encrypt_provider_key(value:str)->str: return _fernet().encrypt(value.encode()).decode()
def decrypt_provider_key(value:str)->str: return _fernet().decrypt(value.encode()).decode()
def get_current_user(credentials:HTTPAuthorizationCredentials|None=Depends(bearer),db:Session=Depends(get_db)):
    if not credentials: raise HTTPException(401,"Please sign in to continue.")
    data=read_token(credentials.credentials,"access")
    if not data: raise HTTPException(401,"Your session has expired. Please sign in again.")
    user=db.get(User,int(data["sub"]))
    if not user or data.get("ver", 0) != user.token_version: raise HTTPException(401,"Your session is no longer valid. Please sign in again.")
    return user
