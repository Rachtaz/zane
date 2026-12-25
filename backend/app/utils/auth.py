
import asyncio
from datetime import UTC, datetime, timedelta
from jose import JWTError, jwt
import bcrypt

from app.config import Settings, settings
from app.errors import BusinessError 
# 发起者的签
ISSUER = "study"

# 把密码哈希
async def hash_password(password:str):
    value=await asyncio.to_thread(bcrypt.hashpw,password.encode(),bcrypt.gensalt())
    return value.decode()
# 确定密码
async def verify_password(password:str,stored:str):
    if len(password.encode())>72:
        return False
    return await asyncio.to_thread(bcrypt.checkpw,password.encode(),stored.encode())
# 创建jwt的工具看是哪一种是长还是短令牌
def create_token(user_id:str,version:int,kind:str):
    now=datetime.now(UTC)
    if kind=="access":
        duration = timedelta(minutes=settings.access_token_minutes)
    else:
        duration = timedelta(minutes=settings.refresh_token_days)
    return jwt.encode(
        {"sub":user_id,
         "ver":version,
         "kind":kind,
         "iss":ISSUER,
         "iat":datetime.now(UTC),
         "exp":datetime.now(UTC)+duration,
         },
         settings.jwt_secret_key,
         algorithm="HS256"
    )
# 解开jwt并且校验
def decode_token(token:str,expected_kind:str)->dict:
    try:
        claims=jwt.decode(token,settings.jwt_secret_key,algorithms="HS256",issuer=ISSUER)
        if claims.get("kind")!=expected_kind or not claims.get("sub") or not isinstance(claims.get("ver"), int):
            raise ValueError("Invalid token claims")
        return claims
    except (JWTError, ValueError, TypeError):
        raise BusinessError("登录凭证无效或已过期", 401) from None

def token_pair(user)->dict:
    return{
        "access_token":create_token(user.id,user.token_version,"access"),
        "refresh_token":create_token(user.id,user.token_version,"refresh"),
        "token_type":"bearer"
    }