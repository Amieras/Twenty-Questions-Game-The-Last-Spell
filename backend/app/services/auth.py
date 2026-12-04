import os, secrets, hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import User, PasswordReset
from ..security import hash_password, verify_password, create_access_token

def user_payload(user:User):
    return {"id":user.id,"email":user.email,"username":user.username,"player_id":user.player_id,"wins":user.wins,"games_played":user.games_played,"total_score":user.total_score,"best_score":user.best_score}
def register(db:Session,email:str,username:str,password:str):
    email=email.lower().strip(); username=username.strip()
    if db.scalar(select(User).where(User.email==email)): raise HTTPException(409,"An account with this email already exists.")
    if db.scalar(select(User).where(User.username==username)): raise HTTPException(409,"That username is already taken.")
    player_id="MC-"+secrets.token_hex(4).upper()
    while db.scalar(select(User).where(User.player_id==player_id)): player_id="MC-"+secrets.token_hex(4).upper()
    user=User(email=email,username=username,player_id=player_id,password_hash=hash_password(password)); db.add(user); db.commit(); db.refresh(user)
    return {"access_token":create_access_token(user.id,user.token_version),"token_type":"bearer","user":user_payload(user)}
def login(db:Session,email:str,password:str):
    user=db.scalar(select(User).where(User.email==email.lower().strip()))
    if not user or not verify_password(password,user.password_hash): raise HTTPException(401,"Email or password is incorrect.")
    return {"access_token":create_access_token(user.id,user.token_version),"token_type":"bearer","user":user_payload(user)}
def request_reset(db:Session,email:str):
    user=db.scalar(select(User).where(User.email==email.lower().strip())); result={"message":"If an account exists for that email, password reset instructions have been created."}
    if user:
        token=secrets.token_urlsafe(32); row=PasswordReset(user_id=user.id,token_hash=hashlib.sha256(token.encode()).hexdigest(),expires_at=datetime.now(timezone.utc)+timedelta(minutes=30)); db.add(row); db.commit()
        if os.getenv("APP_ENV","development")=="development": result["dev_reset_token"]=token
    return result
def reset_password(db:Session,token:str,new_password:str):
    digest=hashlib.sha256(token.encode()).hexdigest(); row=db.scalar(select(PasswordReset).where(PasswordReset.token_hash==digest))
    now=datetime.now(timezone.utc)
    if not row or row.used_at or row.expires_at.replace(tzinfo=timezone.utc)<now: raise HTTPException(400,"This reset link is invalid, expired or already used.")
    user=db.get(User,row.user_id)
    if not user: raise HTTPException(400,"This reset link is invalid or expired.")
    user.password_hash=hash_password(new_password); user.token_version += 1; row.used_at=now
    for other in db.scalars(select(PasswordReset).where(PasswordReset.user_id==user.id,PasswordReset.id!=row.id)).all(): other.used_at=now
    db.commit(); return {"message":"Your password has been updated. You can sign in now."}
