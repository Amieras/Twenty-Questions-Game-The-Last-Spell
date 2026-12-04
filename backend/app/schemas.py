from typing import Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterIn(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=24, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class ProfileIn(BaseModel):
    username: str = Field(min_length=3, max_length=24, pattern=r"^[A-Za-z0-9_]+$")

class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)

class ForgotPasswordIn(BaseModel):
    email: EmailStr

class ResetPasswordIn(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)

class TurnIn(BaseModel):
    text: str = Field(min_length=2, max_length=200)

class UserOut(BaseModel):
    id: int
    email: str
    username: str
    player_id: str
    wins: int
    games_played: int
    total_score: int
    best_score: int
    model_config = ConfigDict(from_attributes=True)

class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProviderKeyIn(BaseModel):
    provider: Literal["openai", "google_genai"]
    model: str = Field(min_length=2, max_length=120)
    api_key: str = Field(min_length=10, max_length=500)
