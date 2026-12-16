from datetime import datetime, timedelta, timezone
import jwt

def create_access_token(token_subject: str, secret_key: str, expires_minutes: int = 30) -> str:
    payload = {
        "sub": token_subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")