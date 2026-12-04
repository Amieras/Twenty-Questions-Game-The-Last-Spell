import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, inspect, text
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from .database import Base, engine, get_db
from .models import User, Game, ProviderKey
from .schemas import RegisterIn, LoginIn, ProfileIn, ChangePasswordIn, ForgotPasswordIn, ResetPasswordIn, TurnIn, ProviderKeyIn
from .security import get_current_user, verify_password, hash_password, encrypt_provider_key
from .services import auth, games

Base.metadata.create_all(bind=engine)
with engine.begin() as connection:
    inspector = inspect(engine)
    if "users" in inspector.get_table_names() and "token_version" not in {c["name"] for c in inspector.get_columns("users")}:
        connection.execute(text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 0"))
    if "games" in inspector.get_table_names() and "curse_distance" not in {c["name"] for c in inspector.get_columns("games")}:
        connection.execute(text("ALTER TABLE games ADD COLUMN curse_distance INTEGER NOT NULL DEFAULT 0"))

app = FastAPI(title="The Last Spell API", version="1.0.0", docs_url=None, redoc_url=None, openapi_url=None)
origins = [os.getenv("FRONTEND_ORIGIN", "http://localhost:3001"), "http://127.0.0.1:3001"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/api/health")
def health():
    return {"ok": True, "service": "Mystery Club API"}

@app.post("/api/auth/register")
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    return auth.register(db, payload.email, payload.username, payload.password)

@app.post("/api/auth/login")
def login(payload: LoginIn, db: Session = Depends(get_db)):
    return auth.login(db, payload.email, payload.password)

@app.get("/api/auth/me")
def me(user: User = Depends(get_current_user)):
    return auth.user_payload(user)

@app.patch("/api/auth/profile")
def update_profile(payload: ProfileIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    username = payload.username.strip()
    existing = db.scalar(select(User).where(User.username == username, User.id != user.id))
    if existing:
        raise HTTPException(status_code=409, detail="That username is already taken.")
    user.username = username
    db.commit()
    db.refresh(user)
    return auth.user_payload(user)

@app.post("/api/auth/change-password")
def change_password(payload: ChangePasswordIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Your current password is incorrect.")
    user.password_hash = hash_password(payload.new_password)
    user.token_version += 1
    db.commit()
    return {"message": "Password changed successfully."}

@app.post("/api/auth/forgot-password")
def forgot_password(payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    return auth.request_reset(db, payload.email)

@app.post("/api/auth/reset-password")
def reset_password(payload: ResetPasswordIn, db: Session = Depends(get_db)):
    return auth.reset_password(db, payload.token, payload.new_password)

@app.post("/api/games")
def new_game(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.create_game(db, user)

@app.get("/api/games/active")
def get_active_game(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.active_game(db, user)

@app.get("/api/games/history")
def game_history(limit: int = 30, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.history(db, user, limit)

@app.get("/api/games/{game_id}")
def get_game(game_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.game_view(games.get_game(db, user, game_id))

@app.post("/api/games/{game_id}/ask")
def ask_question(game_id: str, payload: TurnIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.play_turn(db, user, game_id, "ask", payload.text)

@app.post("/api/games/{game_id}/guess")
def make_guess(game_id: str, payload: TurnIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.play_turn(db, user, game_id, "guess", payload.text)

@app.post("/api/games/{game_id}/hint")
def use_hint(game_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return games.play_turn(db, user, game_id, "hint")

@app.get("/api/settings/provider")
def get_provider(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(ProviderKey).where(ProviderKey.user_id == user.id))
    return {"configured": bool(row), "provider": row.provider if row else "fake", "model": row.model if row else "", "key_hint": "••••••••" if row else None}

@app.put("/api/settings/provider")
def save_provider(payload: ProviderKeyIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(ProviderKey).where(ProviderKey.user_id == user.id))
    encrypted = encrypt_provider_key(payload.api_key.strip())
    if row:
        row.provider, row.model, row.encrypted_key = payload.provider, payload.model.strip(), encrypted
    else:
        db.add(ProviderKey(user_id=user.id, provider=payload.provider, model=payload.model.strip(), encrypted_key=encrypted))
    db.commit()
    return {"configured": True, "provider": payload.provider, "model": payload.model.strip(), "key_hint": "••••••••"}

@app.delete("/api/settings/provider")
def delete_provider(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(ProviderKey).where(ProviderKey.user_id == user.id))
    if row: db.delete(row); db.commit()
    return {"configured": False, "provider": "fake", "message": "Practice mode is now active."}

@app.get("/api/leaderboard")
def leaderboard(limit: int = 20, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))
    users = db.scalars(
        select(User).where(User.games_played > 0)
        .order_by(desc(User.wins), desc(User.total_score), desc(User.best_score))
        .limit(limit)
    ).all()
    return [
        {
            "rank": index + 1, "username": user.username, "player_id": user.player_id,
            "wins": user.wins, "games_played": user.games_played,
            "total_score": user.total_score, "best_score": user.best_score,
        }
        for index, user in enumerate(users)
    ]
