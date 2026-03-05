import jwt
import logging
from typing import Optional, Annotated
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from utils.config import cfg
from database.models import User
from database.database import get_db
from database.crud.users import get_user_by_name

# -------------------------- 密码加密/校验 -----------------------------
logging.getLogger('passlib').setLevel(logging.ERROR)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    兼容明文存储：如果是 bcrypt 哈希则按哈希验，否则直接恒等比较。
    迁移到哈希后无需改代码。
    """
    if hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$"):
        return pwd_context.verify(plain_password, hashed_password)
    return plain_password == hashed_password

# -------------------------- JWT 配置 -----------------------------
secret      = cfg.get_value("jwt", "secret")
algorithm   = cfg.get_value("jwt", "algorithm")
expire_hours = cfg.get_value("jwt", "expire_hours", dtype=int)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# -------------------------- Token 生成 -----------------------------
def create_access_token(
    *,
    sub: str,
    uid: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(hours=expire_hours)
    )
    return jwt.encode({"exp": expire, "sub": sub, "uid": uid}, secret, algorithm=algorithm)

# -------------------------- 依赖：返回 User --------------------------
async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)]
) -> User:
    """
    从 Header 的 Bearer Token 解析并返回整个 User ORM 对象。
    验签失败或用户不存在抛 401。
    """
    cred_err = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        uid: Optional[str] = payload.get("uid")
        if uid is None:
            raise cred_err
    except jwt.PyJWTError:
        raise cred_err

    user = db.get(User, uid)
    if user is None:
        raise cred_err
    return user

# -------------------------- 依赖：仅返回 uid --------------------------
async def get_current_user_id(
    token: Annotated[str, Depends(oauth2_scheme)]
) -> str:
    """只拿 uid，不查库，速度更快；失败抛 401。"""
    cred_err = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        uid: Optional[str] = payload.get("uid")
        if uid is None:
            raise cred_err
    except jwt.PyJWTError:
        raise cred_err
    return uid

# -------------------------- 登录辅助 -----------------------------
def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_name(db, username)
    if not user or not verify_password(password, user.password):
        return None
    return user
