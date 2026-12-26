from datetime import timedelta, datetime
from typing import Any
import json
import secrets
import urllib.error
import urllib.parse
import urllib.request

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import schemas
from app.api import deps
from app.core import security
from app.core.config import get_settings
from app.models.user import User, UserRole
from app.services import email_service

settings = get_settings()
router = APIRouter()


@router.post("/login/access-token", response_model=schemas.Token)
def login_access_token(
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """OAuth2 compatible token login — returns JWT access token."""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user account")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }


@router.post("/login/json")
def login_json(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.LoginJSONRequest,
) -> Any:
    """Strict JSON authentication for single-page application logins."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(
            status_code=401,
            detail=f"Access Denied: Account '{payload.email}' is not registered. Please register first or sign up with Google."
        )
    if not security.verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid password for this registered account.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated. Please contact an administrator.")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = security.create_access_token(user.id, expires_delta=access_token_expires)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value if hasattr(user.role, "value") else str(user.role),
            "company_name": user.company_name,
            "employee_id": user.employee_id,
            "mobile_number": user.mobile_number,
        }
    }


def _verify_google_oauth_token(
    *,
    id_token: str | None = None,
    access_token: str | None = None,
    expected_client_id: str | None = None,
) -> dict:
    """
    Verify a direct Google OAuth 2.0 ID token or access token with Google's servers.
    Returns verified {'email', 'full_name', 'avatar_url', 'google_id'}.
    """
    if not id_token and not access_token:
        raise HTTPException(
            status_code=401,
            detail="Missing Google OAuth token. Please complete sign-in with Google.",
        )

    configured_aud = (settings.GOOGLE_CLIENT_ID or expected_client_id or "").strip()

    try:
        if id_token:
            query = urllib.parse.urlencode({"id_token": id_token})
            url = f"https://oauth2.googleapis.com/tokeninfo?{query}"
            with urllib.request.urlopen(url, timeout=10) as resp:
                info = json.loads(resp.read().decode("utf-8"))

            if configured_aud and info.get("aud") != configured_aud:
                raise HTTPException(status_code=401, detail="Google token audience mismatch.")
            if str(info.get("email_verified", "")).lower() != "true":
                raise HTTPException(status_code=401, detail="Google account email is not verified.")

            email = info.get("email")
            if not email:
                raise HTTPException(status_code=401, detail="Google token did not include an email address.")

            return {
                "email": email,
                "full_name": info.get("name") or email.split("@")[0],
                "avatar_url": info.get("picture"),
                "google_id": info.get("sub"),
            }

        # Verify access_token audience via tokeninfo when a Client ID is configured
        if configured_aud:
            t_query = urllib.parse.urlencode({"access_token": access_token})
            t_url = f"https://oauth2.googleapis.com/tokeninfo?{t_query}"
            with urllib.request.urlopen(t_url, timeout=10) as t_resp:
                t_info = json.loads(t_resp.read().decode("utf-8"))
            if t_info.get("aud") != configured_aud and t_info.get("azp") != configured_aud:
                raise HTTPException(status_code=401, detail="Google access token does not match configured Client ID.")

        # Fetch verified profile from Google's OpenID Connect userinfo endpoint
        req = urllib.request.Request(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            info = json.loads(resp.read().decode("utf-8"))

        if info.get("email_verified") is not True:
            raise HTTPException(status_code=401, detail="Google account email is not verified.")

        email = info.get("email")
        if not email:
            raise HTTPException(status_code=401, detail="Google profile did not include an email address.")

        return {
            "email": email,
            "full_name": info.get("name") or email.split("@")[0],
            "avatar_url": info.get("picture"),
            "google_id": info.get("sub"),
        }
    except HTTPException:
        raise
    except urllib.error.HTTPError:
        raise HTTPException(status_code=401, detail="Invalid or expired Google OAuth token.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to verify token with Google: {exc}")


@router.post("/google-login")
def google_login(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.GoogleLoginRequest,
) -> Any:
    """
    Authenticate or register via direct Google OAuth 2.0 (Google Identity Services).
    Cryptographically verifies the Google token with Google before issuing a JWT.
    """
    verified = _verify_google_oauth_token(
        id_token=payload.id_token,
        access_token=payload.access_token,
        expected_client_id=payload.client_id,
    )
    verified_email = verified["email"]
    verified_name = verified["full_name"]
    verified_avatar = verified["avatar_url"]

    user = db.query(User).filter(User.email == verified_email).first()

    # Map role string safely to UserRole enum
    matched_role = UserRole.VENDOR
    for r in UserRole:
        if r.value.lower() == payload.role.lower():
            matched_role = r
            break

    if not user:
        # Register new verified Google account
        random_temp_pass = secrets.token_urlsafe(16)
        user = User(
            email=verified_email,
            hashed_password=security.get_password_hash(random_temp_pass),
            full_name=verified_name,
            role=matched_role,
            profile_picture_url=verified_avatar,
            is_active=True,
            employee_id=f"EMP-G-{secrets.randbelow(8999) + 1000}" if matched_role != UserRole.VENDOR else None,
            company_name=verified_name if matched_role == UserRole.VENDOR else None
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Your account has been deactivated.")
        if verified_avatar and user.profile_picture_url != verified_avatar:
            user.profile_picture_url = verified_avatar
            db.commit()

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = security.create_access_token(user.id, expires_delta=access_token_expires)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value if hasattr(user.role, "value") else str(user.role),
            "profile_picture_url": user.profile_picture_url,
            "company_name": user.company_name,
            "employee_id": user.employee_id,
            "mobile_number": user.mobile_number,
        }
    }


@router.post("/register", response_model=schemas.User)
def register_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: schemas.UserCreate,
) -> Any:
    """Register a new user. Email must be unique."""
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists",
        )
    if len(user_in.password) < 6:
        raise HTTPException(status_code=422, detail="Password must be at least 6 characters")
    user = User(
        email=user_in.email,
        hashed_password=security.get_password_hash(user_in.password),
        full_name=user_in.full_name,
        mobile_number=user_in.mobile_number,
        employee_id=user_in.employee_id,
        company_name=user_in.company_name,
        role=user_in.role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me", response_model=schemas.User)
def get_my_profile(
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Get the current authenticated user's profile."""
    return current_user


@router.put("/me", response_model=schemas.User)
def update_my_profile(
    *,
    db: Session = Depends(deps.get_db),
    user_in: schemas.UserUpdate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """Update the current authenticated user's profile."""
    if user_in.full_name is not None:
        current_user.full_name = user_in.full_name
    if user_in.mobile_number is not None:
        current_user.mobile_number = user_in.mobile_number
    if user_in.employee_id is not None:
        current_user.employee_id = user_in.employee_id
    if user_in.company_name is not None:
        current_user.company_name = user_in.company_name
    if user_in.profile_picture_url is not None:
        current_user.profile_picture_url = user_in.profile_picture_url
    if user_in.password:
        if len(user_in.password) < 6:
            raise HTTPException(status_code=422, detail="Password must be at least 6 characters")
        current_user.hashed_password = security.get_password_hash(user_in.password)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/forgot-password")
def forgot_password(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.ForgotPasswordRequest,
) -> Any:
    """
    Send a password reset token. Dispatches email via Gmail SMTP / logging service,
    and returns receipt info for UI preview.
    """
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"No registered account found with email '{payload.email}'. Please check spelling or register."
        )
    
    token = secrets.token_urlsafe(32)
    user.reset_token = token
    user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
    db.commit()
    
    # Trigger Gmail SMTP / email dispatcher
    mail_entry = email_service.send_password_reset_email(
        to_email=user.email,
        reset_token=token,
        user_name=user.full_name
    )
    
    return {
        "message": f"Password reset link sent to {user.email}",
        "expires_in": "1 hour",
        "email_dispatched": True,
        "mail_id": mail_entry.get("id"),
        "sent_via_smtp": mail_entry.get("sent_via_smtp", False)
    }


@router.get("/dispatched-emails")
def get_recent_emails() -> Any:
    """Fetch recently dispatched emails (resets, event notifications) for tracking/preview."""
    return email_service.get_dispatched_emails()


@router.get("/registered-accounts")
def get_registered_accounts(db: Session = Depends(deps.get_db)) -> Any:
    """List registered accounts with their roles (no passwords) for directory & role access check."""
    users = db.query(User).filter(User.is_active == True).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role.value if hasattr(u.role, "value") else str(u.role),
            "company_name": u.company_name,
            "employee_id": u.employee_id,
            "avatar_url": u.profile_picture_url
        }
        for u in users
    ]


@router.post("/reset-password")
def reset_password(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.ResetPasswordRequest,
) -> Any:
    """Reset password using a valid reset token."""
    user = db.query(User).filter(User.reset_token == payload.token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    if user.reset_token_expires and user.reset_token_expires < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Reset token has expired")
    if len(payload.new_password) < 6:
        raise HTTPException(status_code=422, detail="Password must be at least 6 characters")
    
    user.hashed_password = security.get_password_hash(payload.new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.commit()
    return {"message": "Password has been reset successfully"}


@router.post("/test-token", response_model=schemas.User)
def test_token(current_user: User = Depends(deps.get_current_user)) -> Any:
    """Test access token validity."""
    return current_user
