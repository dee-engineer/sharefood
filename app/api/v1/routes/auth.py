from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserLogin
from app.core.config import settings
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta
import logging
import httpx
import jwt as pyjwt
import json

router = APIRouter()
logger = logging.getLogger(__name__)

ACCESS_TOKEN_EXPIRE_MINUTES = 60

@router.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    Password must be at least 8 characters, contain uppercase, lowercase, digit, and special character.
    """
    try:
        db_user = UserService.create_user(db, user)
        return {"message": "User created successfully", "user_id": db_user.id}
    except ValueError as ve:
        logger.warning(f"Signup failed: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Unexpected error during signup: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    auth_user = UserService.authenticate_user(db, user.email, user.password)
    if not auth_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    to_encode = {"sub": str(auth_user.id), "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)}
    token = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

@router.post("/social/google")
def google_login(token: str, db: Session = Depends(get_db)):
    # Verify Google token
    try:
        response = httpx.get(f"https://oauth2.googleapis.com/tokeninfo?id_token={token}")
        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid Google token")
        data = response.json()
        email = data.get("email")
        username = data.get("name") or email.split("@")[0]
        if not email:
            raise HTTPException(status_code=400, detail="Google token missing email")
        # Find or create user
        user = db.query(UserService.get_user_by_id.__self__.db.models.User).filter_by(email=email).first()
        if not user:
            user = UserService.create_user(db, type("UserCreate", (), {"username": username, "email": email, "password": "google_oauth"})())
        # Issue JWT
        to_encode = {"sub": str(user.id), "exp": datetime.utcnow() + timedelta(minutes=60)}
        token = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Google login failed: {e}")

@router.post("/social/apple")
def apple_login(token: str, db: Session = Depends(get_db)):
    # Verify Apple identity token (JWT)
    try:
        # Get Apple public keys
        keys_resp = httpx.get("https://appleid.apple.com/auth/keys")
        keys = keys_resp.json()["keys"]
        # Decode header to get kid
        unverified_header = pyjwt.get_unverified_header(token)
        kid = unverified_header["kid"]
        key = next((k for k in keys if k["kid"] == kid), None)
        if not key:
            raise HTTPException(status_code=401, detail="Apple public key not found")
        public_key = pyjwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
        # Decode and verify
        data = pyjwt.decode(token, public_key, algorithms=[unverified_header["alg"]], audience=None, options={"verify_aud": False})
        email = data.get("email")
        username = email.split("@")[0] if email else None
        if not email:
            raise HTTPException(status_code=400, detail="Apple token missing email")
        # Find or create user
        user = db.query(UserService.get_user_by_id.__self__.db.models.User).filter_by(email=email).first()
        if not user:
            user = UserService.create_user(db, type("UserCreate", (), {"username": username, "email": email, "password": "apple_oauth"})())
        # Issue JWT
        to_encode = {"sub": str(user.id), "exp": datetime.utcnow() + timedelta(minutes=60)}
        token = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Apple login failed: {e}")

@router.post("/social/facebook")
def facebook_login(token: str, db: Session = Depends(get_db)):
    # Verify Facebook access token and fetch user info
    try:
        # Verify token
        app_id = "YOUR_FACEBOOK_APP_ID"
        app_secret = "YOUR_FACEBOOK_APP_SECRET"
        debug_url = f"https://graph.facebook.com/debug_token?input_token={token}&access_token={app_id}|{app_secret}"
        debug_resp = httpx.get(debug_url)
        if debug_resp.status_code != 200 or not debug_resp.json().get("data", {}).get("is_valid"):
            raise HTTPException(status_code=401, detail="Invalid Facebook token")
        # Get user info
        user_resp = httpx.get(f"https://graph.facebook.com/me?fields=id,name,email&access_token={token}")
        user_data = user_resp.json()
        email = user_data.get("email")
        username = user_data.get("name") or email.split("@")[0]
        if not email:
            raise HTTPException(status_code=400, detail="Facebook token missing email")
        # Find or create user
        user = db.query(UserService.get_user_by_id.__self__.db.models.User).filter_by(email=email).first()
        if not user:
            user = UserService.create_user(db, type("UserCreate", (), {"username": username, "email": email, "password": "facebook_oauth"})())
        # Issue JWT
        to_encode = {"sub": str(user.id), "exp": datetime.utcnow() + timedelta(minutes=60)}
        token = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Facebook login failed: {e}") 