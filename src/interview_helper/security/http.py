from firebase_admin import auth as firebase_auth
from pydantic import BaseModel
from fastapi import status
from fastapi.exceptions import HTTPException


class TokenError(HTTPException):
    def __init__(self, detail: str, code: int = status.HTTP_401_UNAUTHORIZED):
        super().__init__(
            status_code=code, detail=detail, headers={"WWW-Authenticate": "Bearer"}
        )


class FirebaseUserInfo(BaseModel):
    """User identity extracted from a verified Firebase ID token."""

    uid: str  # Firebase UID — stable, unique user identifier
    email: str | None = None
    name: str | None = None


def verify_firebase_token(token: str) -> FirebaseUserInfo:
    """Verify a Firebase ID token and return decoded user info.

    Raises TokenError (HTTP 401) on any verification failure.
    Firebase Admin SDK must be initialized before calling this function
    (done in main.py's lifespan).
    """
    try:
        decoded = firebase_auth.verify_id_token(token)
    except firebase_auth.ExpiredIdTokenError:
        raise TokenError("Token has expired")
    except firebase_auth.InvalidIdTokenError as e:
        raise TokenError(f"Invalid token: {e}")
    except Exception as e:
        raise TokenError(f"Token verification failed: {e}")

    return FirebaseUserInfo(
        uid=decoded["uid"],
        email=decoded.get("email"),
        name=decoded.get("name"),
    )
